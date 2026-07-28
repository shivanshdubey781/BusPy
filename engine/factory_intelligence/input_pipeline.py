"""
Factory Intelligence

Layout input pipeline.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .digital_factory_model import AnalysisInputSet, DigitalFactoryModel
from .layout_reader import LayoutReader
from .object_extractor import ObjectExtractor


@dataclass(frozen=True, slots=True)
class InputPipelineResult:
    layout_path: str
    model: DigitalFactoryModel
    metadata: dict[str, Any]


class FactoryIntelligenceInputPipeline:
    def __init__(self, layout_reader=None, object_extractor=None):
        self.layout_reader = layout_reader or LayoutReader()
        self.object_extractor = object_extractor or ObjectExtractor()

    def build(self, layout_path, annotations_path=None, model_id="MSL-001", title="Master Site Layout", revision="Rev-00", status="Engineering Baseline"):
        layout_path = Path(layout_path)
        reader_result = self.layout_reader.read(layout_path, annotations_path=annotations_path)
        extraction_result = self.object_extractor.extract(reader_result.source, reader_result.annotations)
        analysis_inputs = self._analysis_inputs(reader_result.annotations, extraction_result.objects)

        model = DigitalFactoryModel(
            model_id=model_id,
            title=title,
            revision=revision,
            status=status,
            source=reader_result.source,
            objects=extraction_result.objects,
            analysis_inputs=analysis_inputs,
            notes="Baseline Digital Factory Model established from the uploaded master site layout.",
            metadata={
                "reader": reader_result.metadata,
                "extraction": extraction_result.metadata,
            },
        )

        return InputPipelineResult(
            layout_path=str(layout_path),
            model=model,
            metadata={
                "reader": reader_result.metadata,
                "extraction": extraction_result.metadata,
            },
        )

    def _analysis_inputs(self, annotations, objects):
        annotations = annotations or {}
        if isinstance(annotations, dict):
            analysis_inputs = annotations.get("analysis_inputs", {}) or {}
        else:
            analysis_inputs = {}

        capacities = tuple(analysis_inputs.get("capacities", ()) or ())
        utilizations = tuple(analysis_inputs.get("utilizations", ()) or ())
        layouts = tuple(analysis_inputs.get("layouts", ()) or ())
        scenarios = tuple(analysis_inputs.get("scenarios", ()) or ())

        if not layouts:
            layouts = (self._baseline_layout(objects),)
        if not scenarios:
            scenarios = (self._baseline_scenario(objects),)

        return AnalysisInputSet(
            capacities=capacities,
            utilizations=utilizations,
            layouts=layouts,
            scenarios=scenarios,
        )

    def _baseline_layout(self, objects):
        plot_area = self._sum_area(objects, "Plot Boundary")
        building_area = self._sum_area(objects, "Building", "Fabrication Shop", "Shed")
        parking_area = self._sum_area(objects, "Parking")
        road_length = self._sum_length(objects, "Road")
        open_area_ratio = 0.0 if plot_area <= 0.0 else max(0.0, 1.0 - ((building_area + parking_area) / plot_area))

        return {
            "layout_name": "MSL-001 Master Site Layout",
            "capacity": building_area,
            "material_travel": road_length,
            "operating_cost": parking_area,
            "expandability": round(open_area_ratio * 100.0, 1),
            "safety": 100.0,
            "utility_efficiency": min(100.0, self._count(objects, "Utility Corridor") * 25.0),
        }

    def _baseline_scenario(self, objects):
        plot_area = self._sum_area(objects, "Plot Boundary")
        building_area = self._sum_area(objects, "Building", "Fabrication Shop", "Shed")
        target = building_area if building_area > 0.0 else plot_area
        return {
            "name": "Baseline Layout",
            "target_production": target,
            "additional_shift": 0.0,
            "capacity_multiplier": 1.0,
            "travel_multiplier": 1.0,
            "cost_multiplier": 1.0,
            "notes": "Baseline scenario derived from the master site layout.",
        }

    def _sum_area(self, objects, *object_types):
        wanted = {item.casefold() for item in object_types}
        return round(
            sum(
                float(getattr(item, "area", 0.0) or 0.0)
                for item in objects
                if item.object_type.casefold() in wanted
            ),
            2,
        )

    def _sum_length(self, objects, *object_types):
        wanted = {item.casefold() for item in object_types}
        return round(
            sum(
                float(getattr(item, "length", 0.0) or 0.0)
                for item in objects
                if item.object_type.casefold() in wanted
            ),
            2,
        )

    def _count(self, objects, *object_types):
        wanted = {item.casefold() for item in object_types}
        return sum(1 for item in objects if item.object_type.casefold() in wanted)
