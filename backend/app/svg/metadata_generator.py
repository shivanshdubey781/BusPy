from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.repositories.engineering_repository import EngineeringRepository
from app.svg.metadata_models import SvgMetadataDocument, SvgMetadataObject
from app.svg.svg_mapper import stable_guid, svg_id_for, text_value


def _dashboard_list(dataset: dict[str, Any], key: str) -> list[dict[str, Any]]:
    value = dataset.get(key)
    return value if isinstance(value, list) else []


def _equipment_records(payload: dict[str, Any]) -> list[dict[str, Any]]:
    value = payload.get("records") or payload.get("equipment") or payload.get("objects")
    return value if isinstance(value, list) else []


class SvgMetadataGenerator:
    def __init__(self, repository: EngineeringRepository | None = None, project_root: Path | None = None) -> None:
        self.repository = repository or EngineeringRepository(project_root)
        self.project_root = project_root or self.repository.project_root

    def generate(self, layout: str = "GA001") -> SvgMetadataDocument:
        dashboard = self.repository.get_dashboard_dataset()
        equipment_master = self.repository.get_equipment_master()
        objects: list[SvgMetadataObject] = []

        buildings = sorted(_dashboard_list(dashboard, "building_scorecard"), key=lambda item: text_value(item, ["building", "name", "code"]))
        for index, building in enumerate(buildings, start=1):
            code = text_value(building, ["building_code", "code", "building"], f"BLD-{index:06d}")
            name = text_value(building, ["building", "building_name", "name"], code)
            objects.append(SvgMetadataObject(
                svg_id=svg_id_for(code),
                guid=stable_guid("BLD", index),
                type="building",
                code=code,
                name=name,
                building=code,
            ))

        departments = sorted(_dashboard_list(dashboard, "department_scorecard"), key=lambda item: text_value(item, ["department", "name", "code"]))
        for index, department in enumerate(departments, start=1):
            code = text_value(department, ["department_code", "code", "department"], f"DEP-{index:06d}")
            name = text_value(department, ["department", "department_name", "name"], code)
            building = text_value(department, ["building", "building_code", "building_name"], "")
            objects.append(SvgMetadataObject(
                svg_id=svg_id_for(code),
                guid=stable_guid("DEP", index),
                type="department",
                code=code,
                name=name,
                building=building or None,
                department=code,
            ))

        equipment = sorted(_equipment_records(equipment_master), key=lambda item: text_value(item, ["equipment_id", "code", "equipment_name", "name"]))
        for index, item in enumerate(equipment, start=1):
            code = text_value(item, ["equipment_id", "equipment_code", "code"], f"EQP-{index:06d}")
            name = text_value(item, ["equipment_name", "name"], code)
            building = text_value(item, ["area_building", "building", "building_name"], "")
            department = text_value(item, ["category", "department", "department_name"], "")
            objects.append(SvgMetadataObject(
                svg_id=svg_id_for(code),
                guid=stable_guid("EQP", index),
                type="equipment",
                code=code,
                name=name,
                building=building or None,
                department=department or None,
            ))

        return SvgMetadataDocument(layout=layout, generated_at=datetime.now(timezone.utc), objects=objects)

    def write(self, output_path: Path | None = None, layout: str = "GA001") -> SvgMetadataDocument:
        document = self.generate(layout)
        target = output_path or self.project_root / "output" / "ga001.metadata.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(document.model_dump(mode="json"), indent=2), encoding="utf-8")
        return document
