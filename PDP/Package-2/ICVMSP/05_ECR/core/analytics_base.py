"""Reusable base class for Engineering Analytics Engines."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from .engineering_constants import ARCHITECTURE_STATUS, ARCHITECTURE_VERSION
from .engineering_logger import EngineeringLogger
from .json_exporter import JSONExporter
from .report_writer import ReportWriter, markdown_table
from .validation import build_building_lookup, build_building_name_map, normalize_number


def _root_from_module(path: Path) -> Path:
    return path.resolve().parents[5]


@dataclass(frozen=True)
class RepositoryPaths:
    package_root: Path
    pmdb_dir: Path
    drawings_dir: Path
    exports_dir: Path
    deliverables_dir: Path


class EngineeringAnalyticsBase:
    engine_id: str = "ECR"
    engine_name: str = "Engineering Analytics Engine"
    engine_version: str = "Rev-00"
    architecture_version: str = ARCHITECTURE_VERSION
    architecture_status: str = ARCHITECTURE_STATUS

    def __init__(self, package_root: Path | None = None, *, engine_id: str | None = None, engine_name: str | None = None):
        self.package_root = package_root or Path(__file__).resolve().parents[2]
        self.paths = RepositoryPaths(
            package_root=self.package_root,
            pmdb_dir=self.package_root / "04_PMDB",
            drawings_dir=self.package_root / "01_Master_Inputs" / "Drawings",
            exports_dir=self.package_root / "08_Exports",
            deliverables_dir=self.package_root / "07_Deliverables",
        )
        self.engine_id = engine_id or self.engine_id
        self.engine_name = engine_name or self.engine_name
        self.logger = EngineeringLogger(self.engine_id)
        self.json_exporter = JSONExporter()
        self.report_writer = ReportWriter()

    def load_json(self, path: Path) -> dict[str, Any]:
        return json.loads(path.read_text(encoding="utf-8"))

    def load_site_master(self) -> dict[str, Any]:
        return self.load_json(self.paths.pmdb_dir / "site_master.json")

    def load_equipment_master(self) -> dict[str, Any]:
        return self.load_json(self.paths.pmdb_dir / "equipment_master.json")

    def load_factory_model(self) -> dict[str, Any]:
        return self.load_json(self.paths.exports_dir / "Digital_Factory_Model.json")

    def load_equipment_records(self) -> list[dict[str, Any]]:
        return list(self.load_equipment_master().get("records", []))

    def load_sources(self) -> dict[str, Any]:
        site_master = self.load_site_master()
        equipment_master = self.load_equipment_master()
        factory_model = self.load_factory_model()
        equipment_records = list(equipment_master.get("records", []))
        return {
            "site_master": site_master,
            "equipment_master": equipment_master,
            "factory_model": factory_model,
            "equipment_records": equipment_records,
            "building_name_map": build_building_name_map(factory_model, equipment_records),
            "building_lookup": build_building_lookup(site_master),
        }

    def write_json(self, path: Path, payload: dict[str, Any], *, metadata: dict[str, Any] | None = None) -> None:
        self.json_exporter.write(path, payload, metadata=metadata)

    def write_markdown(self, path: Path, content: str) -> None:
        self.report_writer.write_markdown(path, content)

    def table(self, headers: list[str], rows: list[list[Any]]) -> str:
        return markdown_table(headers, rows)

    def normalize(self, value: Any) -> float | None:
        return normalize_number(value)

    def run_factory_intelligence_smoke_test(self) -> None:
        from engine.factory_intelligence import FactoryIntelligenceEngine, FactoryIntelligenceInputPipeline

        layout = self.paths.drawings_dir / "Plant_layout.jpeg"
        annotations = self.paths.drawings_dir / "MSL-001.annotations.json"
        input_pipeline = FactoryIntelligenceInputPipeline()
        input_result = input_pipeline.build(
            layout,
            annotations_path=annotations,
            model_id="MSL-001",
            title="Master Site Layout",
            revision="Rev-00",
            status="Engineering Baseline",
        )
        project = SimpleNamespace(
            analysis=SimpleNamespace(capacity=None, utilization=None, layout=None, scenario=None),
            digital_factory_model=input_result.model,
        )
        FactoryIntelligenceEngine().analyze(project=project, digital_factory_model=input_result.model)
