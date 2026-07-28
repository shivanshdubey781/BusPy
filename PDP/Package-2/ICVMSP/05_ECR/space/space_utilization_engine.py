"""
SPA-001 Space Utilization Analytics Engine.

Reads the frozen Package-2 baselines and evaluates equipment footprint,
building utilization, department utilization, plant utilization, and
expansion capacity without modifying PMDB source data.
"""

from __future__ import annotations

import json
import sys
import time
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ECR_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[5]
for path in (REPO_ROOT, ECR_ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from core.analytics_base import EngineeringAnalyticsBase
from core.edqi import build_edqi_summary, write_edqi_outputs
from core.engineering_constants import ARCHITECTURE_STATUS, ARCHITECTURE_VERSION
from core.engineering_constants import SPACE_UTILIZATION_THRESHOLDS, SQM_PER_SQFT
from core.engineering_units import ENGINEERING_UNITS
from core.validation import build_building_name_map, is_missing, normalize_number


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat()


def _round(value: float | None, digits: int = 2) -> float | None:
    return None if value is None else round(float(value), digits)


def _fmt(value: float | int | None, digits: int = 2) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, int):
        return str(value)
    text = f"{float(value):,.{digits}f}"
    return text.rstrip("0").rstrip(".") if digits > 0 else text


def _markdown_table(headers: list[str], rows: list[list[Any]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join("" if cell is None else str(cell) for cell in row) + " |")
    return "\n".join(lines)


def _list_block(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items) if items else "- None"


def _report_common_sections(
    *,
    purpose: str,
    input_files: list[str],
    calculation_method: list[str],
    assumptions: list[str],
    results: str,
    building_summary: str,
    plant_summary: str,
    validation_summary: str,
    edqi_summary: str,
    remarks: list[str],
) -> str:
    return "\n".join(
        [
            "# " + purpose,
            "",
            "## Purpose",
            "",
            purpose,
            "",
            "## Input Files",
            "",
            _list_block(input_files),
            "",
            "## Calculation Method",
            "",
            _list_block(calculation_method),
            "",
            "## Engineering Assumptions",
            "",
            _list_block(assumptions),
            "",
            "## Results",
            "",
            results,
            "",
            "## Building Summary",
            "",
            building_summary,
            "",
            "## Plant Summary",
            "",
            plant_summary,
            "",
            "## Validation Summary",
            "",
            validation_summary,
            "",
            "## Engineering Data Quality",
            "",
            edqi_summary,
            "",
            "## Remarks",
            "",
            _list_block(remarks),
            "",
            "## Generated On",
            "",
            _now(),
            "",
            "## Engine Version",
            "",
            "Rev-00",
            "",
            "## Architecture Version",
            "",
            ARCHITECTURE_VERSION,
        ]
    ) + "\n"


@dataclass(frozen=True)
class SpaceResult:
    engine_id: str
    processing_timestamp: str
    validation: dict[str, Any]
    calculations: dict[str, Any]
    summary: dict[str, Any]


class SpaceUtilizationEngine(EngineeringAnalyticsBase):
    engine_version = "Rev-00"

    def __init__(self, package_root: Path | None = None):
        super().__init__(package_root=package_root, engine_id="SPA-001", engine_name="Space Utilization Analytics Engine")
        self.space_dir = self.paths.package_root / "05_ECR" / "space"

    def run(self) -> SpaceResult:
        start_time = time.time()
        self.logger.info("Initializing Space Utilization Analytics Engine (SPA-001)...")
        self.logger.info(f"Architecture Version: {self.architecture_version}, Status: {self.architecture_status}")

        processing_timestamp = _now()
        self.logger.info("Loading engineering baseline data sources...")
        sources = self.load_sources()
        equipment_records = sources["equipment_records"]
        factory_model = sources["factory_model"]
        building_name_map = build_building_name_map(factory_model, equipment_records)
        building_records = self._building_records(factory_model)
        self.logger.info(f"Loaded {len(equipment_records)} equipment records and {len(building_records)} building records.")

        self.logger.info("Executing space utilization calculations...")
        calculations, validation = self._calculate(equipment_records, building_records, building_name_map, processing_timestamp)
        validation_status = validation.get("validation_status", "PASS")
        if validation_status == "FAIL":
            self.logger.error("Validation failed for space utilization engine!")
        else:
            self.logger.info(f"Validation status: {validation_status}")
        if validation.get("missing_footprint", 0) > 0:
            self.logger.warning(f"Found {validation['missing_footprint']} equipment records with missing footprint area.")

        edqi_summary = build_edqi_summary(equipment_records, engine_id="EDF-001", source_register="MER-001", building_records=building_records)
        write_edqi_outputs(edqi_summary, self.paths.package_root / "05_ECR")

        metadata = self._metadata(validation_status)
        summary = self._standard_summary(calculations, validation, edqi_summary, metadata, processing_timestamp)
        payload = {
            "engine_id": "SPA-001",
            "title": "Space Utilization Analytics Engine",
            "revision": self.engine_version,
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "processing_timestamp": processing_timestamp,
            "source_repositories": self._source_repositories(),
            "validation": validation,
            "summary": summary["summary"],
            "calculations": calculations,
        }

        self.logger.info("Saving calculation outputs...")
        self.write_json(self.space_dir / "space_calculations.json", payload)
        self.write_json(self.space_dir / "space_summary.json", summary)
        self.write_json(self.space_dir / "engine_metadata.json", metadata)

        self.logger.info("Writing standardized engineering reports...")
        self._write_reports(summary["summary"], calculations, validation, edqi_summary)
        self._write_readme()

        plant = calculations["plant_summary"]
        self.logger.summary("Space Utilization Analytics Summary:")
        self.logger.summary(f"  Total Building Area: {plant['total_building_area_sq_m']} {ENGINEERING_UNITS['area']}")
        self.logger.summary(f"  Occupied Area: {plant['occupied_area_sq_m']} {ENGINEERING_UNITS['area']}")
        self.logger.summary(f"  Overall Utilization: {plant['overall_utilization_percent']}%")
        self.logger.summary(f"  Expansion Capacity: {plant['expansion_capacity_percent']}%")

        self.logger.info("Running Factory Intelligence smoke test...")
        self.run_factory_intelligence_smoke_test()
        self.logger.execution_time(time.time() - start_time)

        return SpaceResult(
            engine_id="SPA-001",
            processing_timestamp=processing_timestamp,
            validation=validation,
            calculations=calculations,
            summary=summary,
        )

    def _building_records(self, factory_model: dict[str, Any]) -> list[dict[str, Any]]:
        return [item for item in factory_model.get("objects", []) if str(item.get("object_id", "")).startswith("BLD-")]

    def _source_repositories(self) -> dict[str, str]:
        return {
            "site_master": "PDP/Package-2/ICVMSP/04_PMDB/site_master.json",
            "equipment_master": "PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json",
            "digital_factory_model": "PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json",
        }

    def _metadata(self, validation_status: str) -> dict[str, Any]:
        reports = [
            "Space_Utilization_Report.md",
            "Building_Space_Summary.md",
            "Department_Space_Summary.md",
            "Expansion_Analysis_Report.md",
            "Space_Validation_Report.md",
            "Space_Calculation_Report.md",
        ]
        return {
            "engine_id": "SPA-001",
            "engine_name": "Space Utilization Analytics Engine",
            "version": self.engine_version,
            "architecture_version": ARCHITECTURE_VERSION,
            "execution_status": validation_status,
            "execution_timestamp": _now(),
            "input_files": [
                "04_PMDB/site_master.json",
                "04_PMDB/equipment_master.json",
                "08_Exports/Digital_Factory_Model.json",
            ],
            "output_files": [
                "05_ECR/space/space_summary.json",
                "05_ECR/space/space_calculations.json",
                "05_ECR/space/engine_metadata.json",
                *[f"07_Deliverables/{name}" for name in reports],
            ],
            "validation_status": validation_status,
        }

    def _classify_utilization(self, utilization_percent: float | None) -> str:
        if utilization_percent is None:
            return "Unknown"
        if utilization_percent < SPACE_UTILIZATION_THRESHOLDS["under_utilized_max"]:
            return "Under Utilized"
        if utilization_percent <= SPACE_UTILIZATION_THRESHOLDS["normal_max"]:
            return "Normal"
        if utilization_percent <= SPACE_UTILIZATION_THRESHOLDS["highly_utilized_max"]:
            return "Highly Utilized"
        return "Critical"

    def _calculate(
        self,
        equipment_records: list[dict[str, Any]],
        building_records: list[dict[str, Any]],
        building_name_map: dict[str, str],
        processing_timestamp: str,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        building_totals: dict[str, dict[str, Any]] = {
            item["object_id"]: {
                "building_id": item["object_id"],
                "building_name": item.get("object_name") or item.get("metadata", {}).get("label") or building_name_map.get(item["object_id"], item["object_id"]),
                "total_floor_area_sq_m": normalize_number(item.get("area")),
                "equipment_count": 0,
                "occupied_area_sq_m": 0.0,
                "known_footprint_count": 0,
                "missing_footprint_count": 0,
                "invalid_mapping_count": 0,
                "area_consumers": [],
            }
            for item in building_records
        }
        department_totals: dict[str, dict[str, Any]] = defaultdict(lambda: {
            "department_name": "",
            "equipment_count": 0,
            "occupied_area_sq_m": 0.0,
            "known_footprint_count": 0,
            "missing_footprint_count": 0,
            "building_allocations": defaultdict(float),
        })
        equipment_rows: list[dict[str, Any]] = []

        seen_ids: set[str] = set()
        duplicate_equipment = 0
        missing_building = 0
        missing_footprint = 0
        negative_areas = 0
        invalid_mapping = 0
        known_footprint = 0

        for record in equipment_records:
            equipment_id = str(record.get("equipment_id") or "").strip()
            equipment_name = str(record.get("equipment_name") or "").strip()
            department = str(record.get("category") or "Unknown").strip() or "Unknown"
            quantity = normalize_number(record.get("quantity")) or 0.0
            footprint_sqft = normalize_number(record.get("floor_space_sqft"))
            linked_building_ids = [str(item).strip() for item in record.get("linked_building_ids") or [] if str(item).strip()]
            linked_building_names = list(record.get("linked_building_names") or [])

            if equipment_id in seen_ids:
                duplicate_equipment += 1
            seen_ids.add(equipment_id)
            if not linked_building_ids:
                missing_building += 1
            bad_links = [building_id for building_id in linked_building_ids if building_id not in building_totals]
            invalid_mapping += len(bad_links)
            if footprint_sqft is None:
                missing_footprint += 1
                occupied_area_sq_m = None
            else:
                if footprint_sqft < 0 or quantity < 0:
                    negative_areas += 1
                occupied_area_sq_m = quantity * footprint_sqft * SQM_PER_SQFT
                known_footprint += 1

            valid_links = [building_id for building_id in linked_building_ids if building_id in building_totals]
            allocations: list[dict[str, Any]] = []
            if valid_links:
                for building_id in valid_links:
                    building_totals[building_id]["equipment_count"] += 1
                    if occupied_area_sq_m is None:
                        building_totals[building_id]["missing_footprint_count"] += 1
                    else:
                        share = occupied_area_sq_m / len(valid_links)
                        building_totals[building_id]["occupied_area_sq_m"] += share
                        building_totals[building_id]["known_footprint_count"] += 1
                        building_totals[building_id]["area_consumers"].append(
                            {"equipment_id": equipment_id, "equipment_name": equipment_name, "occupied_area_sq_m": share}
                        )
                        allocations.append(
                            {
                                "building_id": building_id,
                                "building_name": building_totals[building_id]["building_name"],
                                "allocated_occupied_area_sq_m": _round(share),
                            }
                        )
            for building_id in bad_links:
                allocations.append({"building_id": building_id, "building_name": building_id, "allocated_occupied_area_sq_m": None})

            department_totals[department]["department_name"] = department
            department_totals[department]["equipment_count"] += 1
            if occupied_area_sq_m is None:
                department_totals[department]["missing_footprint_count"] += 1
            else:
                department_totals[department]["occupied_area_sq_m"] += occupied_area_sq_m
                department_totals[department]["known_footprint_count"] += 1
                for building_id in valid_links:
                    department_totals[department]["building_allocations"][building_id] += occupied_area_sq_m / len(valid_links)

            equipment_rows.append(
                {
                    "equipment_id": equipment_id,
                    "equipment_name": equipment_name,
                    "department_name": department,
                    "quantity": quantity,
                    "footprint_area_sqft_per_unit": footprint_sqft,
                    "footprint_area_sq_m_per_unit": _round(footprint_sqft * SQM_PER_SQFT) if footprint_sqft is not None else None,
                    "occupied_area_sq_m": _round(occupied_area_sq_m),
                    "linked_building_ids": linked_building_ids,
                    "linked_building_names": linked_building_names,
                    "building_allocations": allocations,
                    "source_register_id": record.get("source_register_id"),
                    "source_row": record.get("source_row"),
                    "calculation_status": "CALCULATED" if occupied_area_sq_m is not None else "NULL_FOOTPRINT_RETAINED",
                }
            )

        building_summary = []
        for building_id, totals in sorted(building_totals.items()):
            floor_area = totals["total_floor_area_sq_m"]
            occupied = totals["occupied_area_sq_m"]
            free_area = None if floor_area is None else max(0.0, floor_area - occupied)
            utilization = None if not floor_area else (occupied / floor_area) * 100.0
            largest = max(totals["area_consumers"], key=lambda item: item["occupied_area_sq_m"], default=None)
            building_summary.append(
                {
                    "building_id": building_id,
                    "building_name": totals["building_name"],
                    "total_floor_area_sq_m": _round(floor_area),
                    "occupied_area_sq_m": _round(occupied),
                    "free_area_sq_m": _round(free_area),
                    "utilization_percent": _round(utilization),
                    "equipment_count": totals["equipment_count"],
                    "largest_area_consumer": largest,
                    "space_classification": self._classify_utilization(utilization),
                    "known_footprint_count": totals["known_footprint_count"],
                    "missing_footprint_count": totals["missing_footprint_count"],
                }
            )

        building_occupied = {item["building_id"]: item["occupied_area_sq_m"] or 0.0 for item in building_summary}
        building_area = {item["building_id"]: item["total_floor_area_sq_m"] or 0.0 for item in building_summary}
        department_summary = []
        for department, totals in sorted(department_totals.items()):
            allocated_area = 0.0
            for building_id, occupied_share in totals["building_allocations"].items():
                building_occ = building_occupied.get(building_id, 0.0)
                if building_occ > 0:
                    allocated_area += building_area.get(building_id, 0.0) * (occupied_share / building_occ)
            occupied = totals["occupied_area_sq_m"]
            free_area = max(0.0, allocated_area - occupied)
            utilization = (occupied / allocated_area) * 100.0 if allocated_area else None
            department_summary.append(
                {
                    "department_name": department,
                    "department_area_sq_m": _round(allocated_area),
                    "occupied_area_sq_m": _round(occupied),
                    "free_area_sq_m": _round(free_area),
                    "utilization_percent": _round(utilization),
                    "equipment_count": totals["equipment_count"],
                    "known_footprint_count": totals["known_footprint_count"],
                    "missing_footprint_count": totals["missing_footprint_count"],
                }
            )

        total_plant_area = self._plant_area()
        total_building_area = sum(item["total_floor_area_sq_m"] or 0.0 for item in building_summary)
        occupied_area = sum(item["occupied_area_sq_m"] or 0.0 for item in building_summary)
        free_area = max(0.0, total_building_area - occupied_area)
        overall_utilization = (occupied_area / total_building_area) * 100.0 if total_building_area else None
        equipment_density = (len(equipment_records) / total_building_area) * 1000.0 if total_building_area else None

        expansion = self._expansion_analysis(building_summary)
        plant_summary = {
            "total_plant_area_sq_m": _round(total_plant_area),
            "total_building_area_sq_m": _round(total_building_area),
            "occupied_area_sq_m": _round(occupied_area),
            "free_area_sq_m": _round(free_area),
            "overall_utilization_percent": _round(overall_utilization),
            "expansion_capacity_percent": _round(100.0 - overall_utilization if overall_utilization is not None else None),
            "equipment_density_per_1000_sq_m": _round(equipment_density),
            "total_equipment": len(equipment_records),
            "known_footprint_count": known_footprint,
            "missing_footprint_count": missing_footprint,
        }

        validation = {
            "equipment_count_expected": len(equipment_records),
            "equipment_count_processed": len(equipment_rows),
            "missing_building": missing_building,
            "missing_floor_area": sum(1 for item in building_summary if item["total_floor_area_sq_m"] is None),
            "missing_footprint": missing_footprint,
            "negative_areas": negative_areas,
            "duplicate_equipment": duplicate_equipment,
            "duplicate_equipment_ids": duplicate_equipment,
            "invalid_mapping": invalid_mapping,
            "calculation_errors": 0,
            "validation_status": "PASS" if duplicate_equipment == 0 and negative_areas == 0 and invalid_mapping == 0 else "FAIL",
            "notes": [
                "Equipment footprint is calculated from quantity multiplied by source floor space.",
                "Source floor space is stored in sq.ft and converted to sq.m for standard reporting.",
                "Missing footprint values remain NULL and are not estimated.",
                "Shared equipment footprint is split equally across linked buildings.",
                "Department floor area is allocated proportionally from occupied footprint within each building.",
            ],
        }

        calculations = {
            "engine_id": "SPA-001",
            "processing_timestamp": processing_timestamp,
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "space_utilization_thresholds": SPACE_UTILIZATION_THRESHOLDS,
            "equipment_records": equipment_rows,
            "building_summary": building_summary,
            "department_summary": department_summary,
            "plant_summary": plant_summary,
            "expansion_analysis": expansion,
        }
        return calculations, validation

    def _plant_area(self) -> float | None:
        factory_model = self.load_factory_model()
        for item in factory_model.get("objects", []):
            if item.get("object_id") in {"PLT-001", "SITE-001"}:
                value = normalize_number(item.get("area"))
                if value is not None:
                    return value
        return None

    def _expansion_analysis(self, building_summary: list[dict[str, Any]]) -> dict[str, Any]:
        by_free_area = sorted(building_summary, key=lambda item: item["free_area_sq_m"] or 0.0, reverse=True)
        nearing_capacity = [
            item for item in building_summary if item["space_classification"] in {"Highly Utilized", "Critical"}
        ]
        return {
            "buildings_with_maximum_free_area": [
                {
                    "building_id": item["building_id"],
                    "building_name": item["building_name"],
                    "free_area_sq_m": item["free_area_sq_m"],
                    "utilization_percent": item["utilization_percent"],
                }
                for item in by_free_area[:5]
            ],
            "buildings_nearing_capacity": [
                {
                    "building_id": item["building_id"],
                    "building_name": item["building_name"],
                    "utilization_percent": item["utilization_percent"],
                    "space_classification": item["space_classification"],
                }
                for item in nearing_capacity
            ],
            "top_5_expansion_candidates": [
                {
                    "building_id": item["building_id"],
                    "building_name": item["building_name"],
                    "free_area_sq_m": item["free_area_sq_m"],
                    "space_classification": item["space_classification"],
                }
                for item in by_free_area[:5]
            ],
        }

    def _standard_summary(
        self,
        calculations: dict[str, Any],
        validation: dict[str, Any],
        edqi: dict[str, Any],
        metadata: dict[str, Any],
        processing_timestamp: str,
    ) -> dict[str, Any]:
        plant = calculations["plant_summary"]
        summary = {
            "engine_id": "SPA-001",
            "title": "Space Utilization Analytics Engine Summary",
            "revision": self.engine_version,
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "processing_timestamp": processing_timestamp,
            "source_baselines": {
                "site_master_register": "SMR-001",
                "equipment_master_register": "MER-001",
                "digital_factory_model": "MSL-001",
                "factory_intelligence_architecture": ARCHITECTURE_VERSION,
            },
            "validation_status": validation["validation_status"],
            "validation": validation,
            "plant_summary": plant,
            "building_summary": calculations["building_summary"],
            "department_summary": calculations["department_summary"],
            "expansion_analysis": calculations["expansion_analysis"],
            "executive_dashboard": {
                "cards": [
                    {"label": "Building Area (sq.m)", "value": _fmt(plant["total_building_area_sq_m"])},
                    {"label": "Occupied Area (sq.m)", "value": _fmt(plant["occupied_area_sq_m"])},
                    {"label": "Free Area (sq.m)", "value": _fmt(plant["free_area_sq_m"])},
                    {"label": "Utilization %", "value": _fmt(plant["overall_utilization_percent"])},
                    {"label": "Equipment Density", "value": _fmt(plant["equipment_density_per_1000_sq_m"])},
                ],
                "chart_data": {
                    "building_utilization": [
                        {
                            "building_id": item["building_id"],
                            "building_name": item["building_name"],
                            "utilization_percent": item["utilization_percent"],
                            "free_area_sq_m": item["free_area_sq_m"],
                        }
                        for item in calculations["building_summary"]
                    ],
                    "department_utilization": [
                        {
                            "department_name": item["department_name"],
                            "utilization_percent": item["utilization_percent"],
                            "occupied_area_sq_m": item["occupied_area_sq_m"],
                        }
                        for item in calculations["department_summary"]
                    ],
                },
            },
            "source_repositories": self._source_repositories(),
        }
        return {
            "metadata": metadata,
            "summary": summary,
            "building_summary": calculations["building_summary"],
            "plant_summary": plant,
            "validation": validation,
            "edqi": edqi,
        }

    def _write_reports(self, summary: dict[str, Any], calculations: dict[str, Any], validation: dict[str, Any], edqi: dict[str, Any]) -> None:
        building_table = _markdown_table(
            ["Building", "Floor Area (sq.m)", "Occupied (sq.m)", "Free (sq.m)", "Utilization %", "Equipment", "Class"],
            [
                [
                    item["building_name"],
                    _fmt(item["total_floor_area_sq_m"]),
                    _fmt(item["occupied_area_sq_m"]),
                    _fmt(item["free_area_sq_m"]),
                    _fmt(item["utilization_percent"]),
                    item["equipment_count"],
                    item["space_classification"],
                ]
                for item in calculations["building_summary"]
            ],
        )
        department_table = _markdown_table(
            ["Department", "Department Area (sq.m)", "Occupied (sq.m)", "Free (sq.m)", "Utilization %", "Equipment"],
            [
                [
                    item["department_name"],
                    _fmt(item["department_area_sq_m"]),
                    _fmt(item["occupied_area_sq_m"]),
                    _fmt(item["free_area_sq_m"]),
                    _fmt(item["utilization_percent"]),
                    item["equipment_count"],
                ]
                for item in calculations["department_summary"]
            ],
        )
        plant = calculations["plant_summary"]
        plant_table = _markdown_table(
            ["Metric", "Value"],
            [
                ["Total Plant Area (sq.m)", _fmt(plant["total_plant_area_sq_m"])],
                ["Total Building Area (sq.m)", _fmt(plant["total_building_area_sq_m"])],
                ["Occupied Area (sq.m)", _fmt(plant["occupied_area_sq_m"])],
                ["Free Area (sq.m)", _fmt(plant["free_area_sq_m"])],
                ["Overall Utilization %", _fmt(plant["overall_utilization_percent"])],
                ["Expansion Capacity %", _fmt(plant["expansion_capacity_percent"])],
                ["Equipment Density / 1000 sq.m", _fmt(plant["equipment_density_per_1000_sq_m"])],
            ],
        )
        validation_table = _markdown_table(
            ["Metric", "Value"],
            [
                ["Equipment Count", validation["equipment_count_processed"]],
                ["Known Values", plant["known_footprint_count"]],
                ["Missing Values", validation["missing_footprint"]],
                ["Invalid Values", validation["negative_areas"] + validation["invalid_mapping"]],
                ["Duplicate IDs", validation["duplicate_equipment"]],
                ["Warnings", len(validation["notes"])],
                ["Errors", validation["calculation_errors"]],
                ["PASS / FAIL", validation["validation_status"]],
            ],
        )
        edqi_table = _markdown_table(
            ["Attribute", "Known", "Missing", "Completeness %"],
            [[item["attribute"], item["known_values"], item["missing_values"], item["completeness_percent"]] for item in edqi.get("attributes", [])],
        )
        expansion = calculations["expansion_analysis"]
        expansion_table = _markdown_table(
            ["Building", "Free Area (sq.m)", "Utilization %", "Class"],
            [
                [item["building_name"], _fmt(item["free_area_sq_m"]), _fmt(item.get("utilization_percent")), item["space_classification"]]
                for item in expansion["top_5_expansion_candidates"]
            ],
        )
        equipment_table = _markdown_table(
            ["Equipment", "Department", "Quantity", "Footprint / Unit (sq.m)", "Occupied (sq.m)", "Status"],
            [
                [
                    item["equipment_name"],
                    item["department_name"],
                    _fmt(item["quantity"]),
                    _fmt(item["footprint_area_sq_m_per_unit"]),
                    _fmt(item["occupied_area_sq_m"]),
                    item["calculation_status"],
                ]
                for item in calculations["equipment_records"][:25]
            ],
        )
        common_input = [
            "PDP/Package-2/ICVMSP/04_PMDB/site_master.json",
            "PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json",
            "PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json",
        ]
        common_method = [
            "Occupied area is calculated as Quantity x Footprint Area.",
            "Source footprint in sq.ft is converted to sq.m using the frozen conversion constant.",
            "Building utilization is Occupied Area / Total Floor Area x 100.",
            "Expansion capacity is Free Area / Total Building Area x 100.",
        ]
        common_assumptions = [
            f"Area unit is `{ENGINEERING_UNITS['area']}`.",
            "Missing footprint values remain NULL.",
            "Shared equipment is split equally across linked buildings.",
            "Utilization thresholds are read from `engineering_constants.py`.",
        ]
        reports = {
            "Space_Utilization_Report.md": _report_common_sections(
                purpose="Space Utilization Report",
                input_files=common_input,
                calculation_method=common_method,
                assumptions=common_assumptions,
                results=plant_table,
                building_summary=building_table,
                plant_summary=plant_table,
                validation_summary=validation_table,
                edqi_summary=edqi_table,
                remarks=["SPA-001 uses the common analytics framework.", "No PMDB source values were modified."],
            ),
            "Building_Space_Summary.md": _report_common_sections(
                purpose="Building Space Summary",
                input_files=common_input,
                calculation_method=common_method,
                assumptions=common_assumptions,
                results=building_table,
                building_summary=building_table,
                plant_summary=plant_table,
                validation_summary=validation_table,
                edqi_summary=edqi_table,
                remarks=["Buildings are classified using frozen utilization thresholds."],
            ),
            "Department_Space_Summary.md": _report_common_sections(
                purpose="Department Space Summary",
                input_files=common_input,
                calculation_method=["Department occupied area is aggregated by equipment category.", "Department area is allocated proportionally from occupied footprint within each building."],
                assumptions=common_assumptions,
                results=department_table,
                building_summary=building_table,
                plant_summary=plant_table,
                validation_summary=validation_table,
                edqi_summary=edqi_table,
                remarks=["Department summaries are dashboard-ready analytical allocations."],
            ),
            "Expansion_Analysis_Report.md": _report_common_sections(
                purpose="Expansion Analysis Report",
                input_files=common_input,
                calculation_method=["Expansion candidates are ranked by maximum free building area.", "Buildings nearing capacity are classified as Highly Utilized or Critical."],
                assumptions=common_assumptions,
                results=expansion_table,
                building_summary=building_table,
                plant_summary=plant_table,
                validation_summary=validation_table,
                edqi_summary=edqi_table,
                remarks=["Top 5 candidates are selected from the current building utilization output."],
            ),
            "Space_Validation_Report.md": _report_common_sections(
                purpose="Space Validation Report",
                input_files=common_input,
                calculation_method=["Validation checks missing building links, missing floor area, missing footprint, negative areas, duplicate equipment, and invalid mappings."],
                assumptions=["Missing footprint is reportable data quality information and is not estimated."],
                results=validation_table,
                building_summary=building_table,
                plant_summary=plant_table,
                validation_summary=validation_table,
                edqi_summary=edqi_table,
                remarks=["Validation follows the Utility Analytics Standard format."],
            ),
            "Space_Calculation_Report.md": _report_common_sections(
                purpose="Space Calculation Report",
                input_files=common_input,
                calculation_method=common_method,
                assumptions=common_assumptions,
                results=equipment_table,
                building_summary=building_table,
                plant_summary=plant_table,
                validation_summary=validation_table,
                edqi_summary=edqi_table,
                remarks=["The equipment table shows the first 25 records; full calculations are in `space_calculations.json`."],
            ),
        }
        for filename, body in reports.items():
            self.write_markdown(self.paths.deliverables_dir / filename, body)

    def _write_readme(self) -> None:
        readme = """# SPA-001 Space Utilization Analytics Engine

## Purpose

Calculate and report building, department, and plant space utilization from frozen Package-2 engineering baselines.

## Inputs

- `PDP/Package-2/ICVMSP/04_PMDB/site_master.json`
- `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`
- `PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json`

## Outputs

- `space_calculations.json` (equipment, building, department, plant, and expansion calculations)
- `space_summary.json` (standardized summary structure with plant, building, validation, and EDQI metrics)
- `engine_metadata.json` (execution audit trail metadata)

## Generated Reports

- `Space_Utilization_Report.md`
- `Building_Space_Summary.md`
- `Department_Space_Summary.md`
- `Expansion_Analysis_Report.md`
- `Space_Validation_Report.md`
- `Space_Calculation_Report.md`

## Dependencies

- `core.analytics_base` (base engine framework)
- `core.engineering_constants` (space thresholds and unit conversion constants)
- `core.engineering_units` (standard engineering units)
- `core.engineering_logger` (centralized logging)
- `core.edqi` (engineering data quality reporting)

## Future Extensions

- Add what-if equipment placement scenarios.
- Add reserved aisle, WIP, and logistics corridor space analytics when source data is available.
"""
        self.write_markdown(self.space_dir / "README.md", readme)


def main() -> SpaceResult:
    return SpaceUtilizationEngine().run()


if __name__ == "__main__":
    main()
