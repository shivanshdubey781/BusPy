"""
Factory Intelligence

Digital Factory Model structures.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping


@dataclass(frozen=True, slots=True)
class LayoutSource:
    path: str
    format: str
    supported: bool
    size_bytes: int = 0
    width: float | None = None
    height: float | None = None
    checksum: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class FactoryObject:
    object_id: str
    object_type: str
    geometry: dict[str, Any]
    layer: str
    coordinates: tuple[tuple[float, float], ...] = field(default_factory=tuple)
    area: float | None = None
    length: float | None = None
    relationships: dict[str, tuple[str, ...]] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class AnalysisInputSet:
    capacities: tuple[dict[str, Any], ...] = field(default_factory=tuple)
    utilizations: tuple[dict[str, Any], ...] = field(default_factory=tuple)
    layouts: tuple[dict[str, Any], ...] = field(default_factory=tuple)
    scenarios: tuple[dict[str, Any], ...] = field(default_factory=tuple)


@dataclass(frozen=True, slots=True)
class DigitalFactoryModel:
    model_id: str
    title: str
    revision: str
    status: str
    source: LayoutSource
    objects: tuple[FactoryObject, ...] = field(default_factory=tuple)
    analysis_inputs: AnalysisInputSet = field(default_factory=AnalysisInputSet)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    notes: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self):
        return {
            "model_id": self.model_id,
            "title": self.title,
            "revision": self.revision,
            "status": self.status,
            "source": asdict(self.source),
            "objects": [asdict(item) for item in self.objects],
            "analysis_inputs": asdict(self.analysis_inputs),
            "created_at": self.created_at,
            "notes": self.notes,
            "metadata": self.metadata,
        }

    def objects_by_type(self, *object_types: str):
        wanted = {object_type.casefold() for object_type in object_types if object_type}
        return tuple(
            item for item in self.objects
            if item.object_type.casefold() in wanted
        )

    def total_area(self, *object_types: str):
        items = self.objects_by_type(*object_types) if object_types else self.objects
        return round(sum(float(item.area or 0.0) for item in items), 2)

    def total_length(self, *object_types: str):
        items = self.objects_by_type(*object_types) if object_types else self.objects
        return round(sum(float(item.length or 0.0) for item in items), 2)

    def summary(self):
        plot = self.objects_by_type("Plot Boundary")
        buildings = self.objects_by_type("Building", "Fabrication Shop", "Shed")
        roads = self.objects_by_type("Road")
        gates = self.objects_by_type("Gate")
        parking = self.objects_by_type("Parking")
        green = self.objects_by_type("Green Area")
        utilities = self.objects_by_type("Utility Corridor")
        labels = self.objects_by_type("Label")

        plot_area = self.total_area("Plot Boundary")
        building_area = self.total_area("Building", "Fabrication Shop", "Shed")
        parking_area = self.total_area("Parking")
        road_length = self.total_length("Road")

        open_area_ratio = 0.0
        if plot_area > 0.0:
            open_area_ratio = max(0.0, 1.0 - ((building_area + parking_area) / plot_area))

        return {
            "plot_count": len(plot),
            "building_count": len(buildings),
            "road_count": len(roads),
            "gate_count": len(gates),
            "parking_count": len(parking),
            "green_area_count": len(green),
            "utility_corridor_count": len(utilities),
            "label_count": len(labels),
            "plot_area": plot_area,
            "building_area": building_area,
            "parking_area": parking_area,
            "road_length": road_length,
            "open_area_ratio": round(open_area_ratio * 100.0, 1),
        }

    def to_layout_metrics(self, layout_name: str | None = None):
        from .layout_comparator import LayoutMetrics

        summary = self.summary()
        layout_name = layout_name or self.title
        return LayoutMetrics(
            layout_name=layout_name,
            capacity=summary["building_area"],
            material_travel=summary["road_length"],
            operating_cost=summary["parking_area"],
            expandability=summary["open_area_ratio"],
            safety=100.0 if summary["gate_count"] >= 1 else 0.0,
            utility_efficiency=min(100.0, summary["utility_corridor_count"] * 25.0),
        )

    def to_scenario_record(self, scenario_name: str | None = None):
        summary = self.summary()
        scenario_name = scenario_name or f"{self.model_id}-Baseline"
        current_capacity = summary["building_area"]
        target_production = current_capacity
        return {
            "name": scenario_name,
            "target_production": target_production,
            "additional_shift": 0.0,
            "capacity_multiplier": 1.0,
            "travel_multiplier": 1.0,
            "cost_multiplier": 1.0,
            "notes": "Baseline digital factory model.",
        }

    def to_analysis_inputs(self):
        return self.analysis_inputs

    def with_analysis_inputs(self, analysis_inputs: AnalysisInputSet):
        return DigitalFactoryModel(
            model_id=self.model_id,
            title=self.title,
            revision=self.revision,
            status=self.status,
            source=self.source,
            objects=self.objects,
            analysis_inputs=analysis_inputs,
            created_at=self.created_at,
            notes=self.notes,
            metadata=self.metadata,
        )
