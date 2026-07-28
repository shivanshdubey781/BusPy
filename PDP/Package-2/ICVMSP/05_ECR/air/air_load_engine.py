"""
AIR-001 Compressed Air Load Engine.

Calculation and reporting only.
Reads the frozen Package-2 engineering baselines and generates reusable
compressed-air analytics outputs without modifying the source repositories.
"""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any

ECR_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[5]
for path in (REPO_ROOT, ECR_ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from core.analytics_base import EngineeringAnalyticsBase
from core.engineering_constants import AIR_SIMULTANEITY_FACTOR, ARCHITECTURE_STATUS, ARCHITECTURE_VERSION
from core.engineering_constants import CFM_PER_CMH
from core.engineering_constants import STANDARD_COMPRESSOR_RATINGS_CFM
from core.validation import build_building_name_map, normalize_number
from engine.factory_intelligence import FactoryIntelligenceEngine, FactoryIntelligenceInputPipeline

DEFAULT_DIVERSITY_FACTOR = AIR_SIMULTANEITY_FACTOR


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat()


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _normalize_number(value: Any) -> float | None:
    if value in (None, "", "NA", "N/A", "na", "n/a"):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _parse_air_requirement(value: Any) -> tuple[float | None, str | None]:
    if value in (None, "", "NA", "N/A", "na", "n/a"):
        return None, None
    text = str(value).strip().replace(",", "")
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*(CFM|CMH)\b", text, re.IGNORECASE)
    if not match:
        return None, None
    amount = float(match.group(1).replace(",", ""))
    unit = match.group(2).upper()
    if unit == "CMH":
        amount *= CFM_PER_CMH
        unit = "CFM"
    return amount, unit


def _fmt(value: float | int | None, digits: int = 2) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, int):
        return f"{value}"
    text = f"{float(value):,.{digits}f}"
    return text.rstrip("0").rstrip(".") if digits > 0 else text


def _next_standard_rating(required: float, ratings: tuple[float, ...]) -> float:
    for rating in ratings:
        if rating >= required:
            return rating
    return ratings[-1]


def _markdown_table(headers: list[str], rows: list[list[Any]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join("" if cell is None else str(cell) for cell in row) + " |")
    return "\n".join(lines)


def _building_name_map(model: dict[str, Any], equipment_records: list[dict[str, Any]]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for record in equipment_records:
        for building_id, building_name in zip(record.get("linked_building_ids") or [], record.get("linked_building_names") or []):
            if building_id and building_name and building_id not in mapping:
                mapping[building_id] = building_name
    for item in model.get("objects", []):
        if str(item.get("object_id", "")).startswith("BLD-"):
            mapping.setdefault(
                item["object_id"],
                item.get("metadata", {}).get("label")
                or item.get("object_name")
                or item.get("object_type")
                or item["object_id"],
            )
    return mapping


@dataclass(frozen=True)
class LoadResult:
    engine_id: str
    processing_timestamp: str
    diversity_factor: float
    source_paths: dict[str, str]
    validation: dict[str, Any]
    calculations: dict[str, Any]
    summary: dict[str, Any]


class AirLoadEngine(EngineeringAnalyticsBase):
    def __init__(self, package_root: Path | None = None):
        super().__init__(package_root=package_root, engine_id="AIR-001", engine_name="Compressed Air Load Engine")
        self.air_dir = self.paths.package_root / "05_ECR" / "air"

    def run(self) -> LoadResult:
        import time
        start_time = time.time()
        self.logger.info("Initializing Compressed Air Load Engine (AIR-001)...")
        self.logger.info(f"Architecture Version: {self.architecture_version}, Status: {self.architecture_status}")
        
        processing_timestamp = _now()
        self.logger.info("Loading engineering baseline data sources...")
        sources = self.load_sources()
        site_master = sources["site_master"]
        equipment_master = sources["equipment_master"]
        digital_factory_model = sources["factory_model"]
        equipment_records = sources["equipment_records"]
        building_name_map = build_building_name_map(digital_factory_model, equipment_records)
        self.logger.info(f"Loaded {len(equipment_records)} equipment records successfully.")

        self.logger.info("Executing compressed air load calculations...")
        calculations, validation = self._calculate(equipment_records, building_name_map, processing_timestamp)
        
        val_status = validation.get("validation_status", "PASS")
        if val_status == "FAIL":
            self.logger.error("Validation failed for compressed air load engine!")
        else:
            self.logger.info(f"Validation status: {val_status}")

        if validation.get("duplicate_equipment_ids", 0) > 0:
            self.logger.warning(f"Found {validation['duplicate_equipment_ids']} duplicate equipment IDs!")
        if validation.get("air_requirement_textual", 0) > 0:
            self.logger.warning(f"Found {validation['air_requirement_textual']} textual air requirements!")

        summary = self._build_summary(site_master, equipment_master, building_name_map, calculations, validation, processing_timestamp)

        payload = {
            "engine_id": "AIR-001",
            "title": "Compressed Air Load Engine",
            "revision": "Rev-00",
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "processing_timestamp": processing_timestamp,
            "diversity_factor": DEFAULT_DIVERSITY_FACTOR,
            "source_repositories": {
                "site_master": "PDP/Package-2/ICVMSP/04_PMDB/site_master.json",
                "equipment_master": "PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json",
                "digital_factory_model": "PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json",
            },
            "validation": validation,
            "summary": summary,
            "calculations": calculations,
        }

        self.logger.info("Saving initial calculation outputs...")
        self.write_json(self.air_dir / "air_calculations.json", payload)
        self.write_json(self.air_dir / "air_summary.json", summary)
        
        self.logger.info("Writing preliminary engineering reports...")
        self._write_reports(summary, calculations, validation, processing_timestamp)

        self.logger.info("Running standardization pass...")
        from standardize_analytics_outputs import standardize_engine
        standardize_engine("AIR-001")
        self.logger.info("Standardization pass complete.")

        plant = summary["plant_summary"]
        self.logger.summary("Compressed Air Analytics Summary:")
        self.logger.summary(f"  Total Equipment: {plant['total_equipment']}")
        self.logger.summary(f"  Connected Air: {plant['connected_load_cfm']} CFM")
        self.logger.summary(f"  Demand Air: {plant['demand_load_cfm']} CFM")
        self.logger.summary(f"  Recommended Compressor: {plant['recommended_standard_compressor_cfm']} CFM")

        self.logger.info("Running Factory Intelligence smoke test...")
        self.run_factory_intelligence_smoke_test()

        elapsed = time.time() - start_time
        self.logger.execution_time(elapsed)

        return LoadResult(
            engine_id="AIR-001",
            processing_timestamp=processing_timestamp,
            diversity_factor=DEFAULT_DIVERSITY_FACTOR,
            source_paths=payload["source_repositories"],
            validation=validation,
            calculations=calculations,
            summary=summary,
        )

    def _calculate(
        self,
        equipment_records: list[dict[str, Any]],
        building_name_map: dict[str, str],
        processing_timestamp: str,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        equipment_rows: list[dict[str, Any]] = []
        building_totals: dict[str, dict[str, Any]] = defaultdict(lambda: {
            "equipment_count": 0,
            "connected_load_cfm": 0.0,
            "demand_load_cfm": 0.0,
        })
        department_totals: dict[str, dict[str, Any]] = defaultdict(lambda: {
            "equipment_count": 0,
            "connected_load_cfm": 0.0,
            "demand_load_cfm": 0.0,
        })

        seen_ids: set[str] = set()
        duplicate_ids = 0
        negative_values = 0
        zero_values = 0
        calculation_errors = 0
        missing_building_mapping = 0
        missing_air_ids: list[str] = []
        numeric_records = 0
        textual_records = 0
        blank_records = 0
        shared_equipment = 0
        connected_load = 0.0
        total_equipment = len(equipment_records)

        for record in equipment_records:
            equipment_id = str(record.get("equipment_id") or "").strip()
            equipment_name = str(record.get("equipment_name") or "").strip()
            category = str(record.get("category") or "Unknown").strip() or "Unknown"
            quantity = _normalize_number(record.get("quantity"))
            air_requirement_raw = record.get("air_requirement")
            air_per_unit_cfm, air_unit = _parse_air_requirement(air_requirement_raw)
            linked_building_ids = list(record.get("linked_building_ids") or [])
            linked_building_names = list(record.get("linked_building_names") or [])

            if equipment_id in seen_ids:
                duplicate_ids += 1
            seen_ids.add(equipment_id)

            if quantity is not None and quantity < 0:
                negative_values += 1
            if air_per_unit_cfm is not None and air_per_unit_cfm < 0:
                negative_values += 1
            if quantity == 0:
                zero_values += 1
            if not linked_building_ids:
                missing_building_mapping += 1

            if air_per_unit_cfm is None:
                missing_air_ids.append(equipment_id)
                if isinstance(air_requirement_raw, str) and air_requirement_raw.strip():
                    if air_requirement_raw.strip().upper() in {"NA", "N/A"}:
                        blank_records += 1
                    else:
                        textual_records += 1
                else:
                    blank_records += 1
                equipment_connected = None
                equipment_demand = None
                building_allocations = []
                record_status = "NULL_AIR_RETAINED"
            else:
                numeric_records += 1
                equipment_connected = (quantity or 0.0) * air_per_unit_cfm
                equipment_demand = equipment_connected * DEFAULT_DIVERSITY_FACTOR
                connected_load += equipment_connected

                building_allocations = []
                if linked_building_ids:
                    if len(linked_building_ids) > 1:
                        shared_equipment += 1
                    share_connected = equipment_connected / len(linked_building_ids)
                    share_demand = equipment_demand / len(linked_building_ids)
                    for building_id in linked_building_ids:
                        building_name = building_name_map.get(building_id) or next(
                            (name for bid, name in zip(linked_building_ids, linked_building_names) if bid == building_id),
                            building_id,
                        )
                        building_allocations.append(
                            {
                                "building_id": building_id,
                                "building_name": building_name,
                                "allocated_connected_load_cfm": round(share_connected, 2),
                                "allocated_demand_load_cfm": round(share_demand, 2),
                            }
                        )
                        building_totals[building_id]["connected_load_cfm"] += share_connected
                        building_totals[building_id]["demand_load_cfm"] += share_demand
                else:
                    calculation_errors += 1
                record_status = "CALCULATED"

            if linked_building_ids:
                for building_id in linked_building_ids:
                    building_totals[building_id]["equipment_count"] += 1
            department_totals[category]["equipment_count"] += 1
            if equipment_connected is not None and equipment_demand is not None:
                department_totals[category]["connected_load_cfm"] += equipment_connected
                department_totals[category]["demand_load_cfm"] += equipment_demand

            equipment_rows.append(
                {
                    "equipment_id": equipment_id,
                    "equipment_name": equipment_name,
                    "category": category,
                    "quantity": quantity,
                    "air_requirement_raw": air_requirement_raw,
                    "air_requirement_unit": air_unit,
                    "air_requirement_cfm_per_unit": round(air_per_unit_cfm, 2) if air_per_unit_cfm is not None else None,
                    "connected_load_cfm": round(equipment_connected, 2) if equipment_connected is not None else None,
                    "demand_load_cfm": round(equipment_demand, 2) if equipment_demand is not None else None,
                    "demand_factor": DEFAULT_DIVERSITY_FACTOR if equipment_connected is not None else None,
                    "linked_building_ids": linked_building_ids,
                    "linked_building_names": linked_building_names,
                    "building_allocations": building_allocations,
                    "source_register_id": record.get("source_register_id"),
                    "source_row": record.get("source_row"),
                    "calculation_status": record_status,
                }
            )

        building_summary = []
        for building_id, totals in sorted(building_totals.items()):
            building_summary.append(
                {
                    "building_id": building_id,
                    "building_name": building_name_map.get(building_id, building_id),
                    "equipment_count": totals["equipment_count"],
                    "connected_load_cfm": round(totals["connected_load_cfm"], 2),
                    "demand_load_cfm": round(totals["demand_load_cfm"], 2),
                    "compressor_allocation": "Future",
                    "remarks": "Shared equipment allocated equally across linked buildings.",
                }
            )

        department_summary = []
        for category, totals in sorted(department_totals.items(), key=lambda item: (-item[1]["connected_load_cfm"], item[0])):
            department_summary.append(
                {
                    "department_name": category,
                    "equipment_count": totals["equipment_count"],
                    "connected_load_cfm": round(totals["connected_load_cfm"], 2),
                    "demand_load_cfm": round(totals["demand_load_cfm"], 2),
                }
            )

        demand_load = connected_load * DEFAULT_DIVERSITY_FACTOR
        required_capacity = demand_load
        recommended_capacity = _next_standard_rating(required_capacity, STANDARD_COMPRESSOR_RATINGS_CFM)

        plant_summary = {
            "total_equipment": total_equipment,
            "air_equipment_count": numeric_records,
            "air_equipment_with_null_requirement": len(missing_air_ids),
            "textual_requirement_count": textual_records,
            "shared_equipment": shared_equipment,
            "connected_load_cfm": round(connected_load, 2),
            "demand_load_cfm": round(demand_load, 2),
            "required_compressor_capacity_cfm": round(required_capacity, 2),
            "recommended_standard_compressor_cfm": recommended_capacity,
            "largest_consumer_building_id": None,
            "largest_consumer_building_name": None,
            "largest_consumer_connected_load_cfm": None,
            "largest_consumer_demand_load_cfm": None,
        }

        if building_summary:
            largest = max(building_summary, key=lambda item: float(item["connected_load_cfm"] or 0.0))
            plant_summary["largest_consumer_building_id"] = largest["building_id"]
            plant_summary["largest_consumer_building_name"] = largest["building_name"]
            plant_summary["largest_consumer_connected_load_cfm"] = largest["connected_load_cfm"]
            plant_summary["largest_consumer_demand_load_cfm"] = largest["demand_load_cfm"]

        validation = {
            "equipment_count_expected": total_equipment,
            "equipment_count_processed": len(equipment_records),
            "air_equipment_processed": numeric_records,
            "air_equipment_missing_requirement": len(missing_air_ids),
            "air_requirement_textual": textual_records,
            "air_requirement_blank": blank_records,
            "duplicate_equipment_ids": duplicate_ids,
            "missing_building_mapping": missing_building_mapping,
            "negative_values": negative_values,
            "zero_values": zero_values,
            "calculation_errors": calculation_errors,
            "validation_status": "PASS"
            if duplicate_ids == 0 and missing_building_mapping == 0 and negative_values == 0 and calculation_errors == 0
            else "FAIL",
            "notes": [
                "Numeric air requirements were converted to CFM where the source used CMH.",
                "Text-only air requirements were retained as NULL and reported separately.",
                "Blank or NA air requirements were retained as NULL and reported separately.",
                "Shared air loads were split equally across linked buildings for building-level summaries.",
                "No air values were estimated or manually edited.",
            ],
        }

        calculations = {
            "engine_id": "AIR-001",
            "processing_timestamp": processing_timestamp,
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "diversity_factor": DEFAULT_DIVERSITY_FACTOR,
            "equipment_records": equipment_rows,
            "building_summary": building_summary,
            "department_summary": department_summary,
            "plant_summary": plant_summary,
        }

        return calculations, validation

    def _build_summary(
        self,
        site_master: dict[str, Any],
        equipment_master: dict[str, Any],
        building_name_map: dict[str, str],
        calculations: dict[str, Any],
        validation: dict[str, Any],
        processing_timestamp: str,
    ) -> dict[str, Any]:
        plant = calculations["plant_summary"]
        return {
            "engine_id": "AIR-001",
            "title": "Compressed Air Load Engine Summary",
            "revision": "Rev-00",
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "processing_timestamp": processing_timestamp,
            "diversity_factor": DEFAULT_DIVERSITY_FACTOR,
            "source_baselines": {
                "site_master_register": site_master.get("register_id", "SMR-001"),
                "equipment_master_register": equipment_master.get("register_id", "MER-001"),
                "digital_factory_model": "MSL-001",
                "factory_intelligence_architecture": ARCHITECTURE_VERSION,
            },
            "validation_status": validation["validation_status"],
            "validation": validation,
            "plant_summary": plant,
            "building_summary": calculations["building_summary"],
            "department_summary": calculations["department_summary"],
            "executive_dashboard": {
                "cards": [
                    {"label": "Equipment", "value": plant["total_equipment"]},
                    {"label": "Air Records", "value": plant["air_equipment_count"]},
                    {"label": "Connected Air (CFM)", "value": _fmt(plant["connected_load_cfm"])},
                    {"label": "Demand Air (CFM)", "value": _fmt(plant["demand_load_cfm"])},
                    {"label": "Recommended Compressor (CFM)", "value": _fmt(plant["recommended_standard_compressor_cfm"])},
                ],
                "largest_consumer_building": {
                    "building_id": plant["largest_consumer_building_id"],
                    "building_name": plant["largest_consumer_building_name"],
                    "connected_load_cfm": plant["largest_consumer_connected_load_cfm"],
                    "demand_load_cfm": plant["largest_consumer_demand_load_cfm"],
                },
                "chart_data": {
                    "building_loads": [
                        {
                            "building_id": item["building_id"],
                            "building_name": item["building_name"],
                            "connected_load_cfm": item["connected_load_cfm"],
                            "demand_load_cfm": item["demand_load_cfm"],
                        }
                        for item in calculations["building_summary"]
                    ],
                    "department_loads": [
                        {
                            "department_name": item["department_name"],
                            "connected_load_cfm": item["connected_load_cfm"],
                            "demand_load_cfm": item["demand_load_cfm"],
                        }
                        for item in calculations["department_summary"]
                    ],
                },
            },
            "source_repositories": {
                "site_master": "PDP/Package-2/ICVMSP/04_PMDB/site_master.json",
                "equipment_master": "PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json",
                "digital_factory_model": "PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json",
            },
            "building_lookup": building_name_map,
        }

    def _write_reports(self, summary: dict[str, Any], calculations: dict[str, Any], validation: dict[str, Any], processing_timestamp: str) -> None:
        plant = summary["plant_summary"]
        building_rows = []
        for item in summary["building_summary"]:
            building_rows.append(
                [
                    item["building_name"],
                    item["equipment_count"],
                    _fmt(item["connected_load_cfm"]),
                    _fmt(item["demand_load_cfm"]),
                    item["compressor_allocation"],
                    item["remarks"],
                ]
            )

        load_report = [
            "# Air Load Report",
            "",
            "- Engine ID: `AIR-001`",
            f"- Processing Timestamp: `{processing_timestamp}`",
            f"- Architecture Version: `{ARCHITECTURE_VERSION}`",
            f"- Architecture Status: `{ARCHITECTURE_STATUS}`",
            f"- Diversity Factor: `{DEFAULT_DIVERSITY_FACTOR}`",
            f"- Equipment Processed: `{plant['total_equipment']}`",
            f"- Air Records with Numeric Requirement: `{plant['air_equipment_count']}`",
            f"- Records with NULL / Textual Air Requirement: `{plant['air_equipment_with_null_requirement']}`",
            "",
            "## Plant Summary",
            "",
            f"- Connected Air Load: `{_fmt(plant['connected_load_cfm'])} CFM`",
            f"- Demand Air Load: `{_fmt(plant['demand_load_cfm'])} CFM`",
            f"- Required Compressor Capacity: `{_fmt(plant['required_compressor_capacity_cfm'])} CFM`",
            f"- Recommended Standard Compressor: `{_fmt(plant['recommended_standard_compressor_cfm'])} CFM`",
            f"- Largest Consumer Building: `{plant['largest_consumer_building_name']}`",
            "",
            "## Calculation Notes",
            "",
            "- Connected air load is calculated from quantity multiplied by the numeric air requirement.",
            "- CMH values are converted to CFM before aggregation.",
            f"- Demand air load applies the configurable simultaneity factor of {DEFAULT_DIVERSITY_FACTOR}.",
            "- Text-only air requirements remain NULL and are excluded from load math.",
        ]
        self.write_markdown(self.paths.deliverables_dir / "Air_Load_Report.md", "\n".join(load_report) + "\n")

        building_report = [
            "# Building Air Summary",
            "",
            _markdown_table(
                ["Building Name", "Equipment Count", "Connected Air (CFM)", "Demand Air (CFM)", "Compressor Allocation", "Remarks"],
                building_rows,
            ),
        ]
        self.write_markdown(self.paths.deliverables_dir / "Building_Air_Summary.md", "\n".join(building_report) + "\n")

        comp_report = [
            "# Compressor Recommendation",
            "",
            _markdown_table(
                ["Metric", "Value"],
                [
                    ["Demand Air Load (CFM)", _fmt(plant["demand_load_cfm"])],
                    ["Required Capacity (CFM)", _fmt(plant["required_compressor_capacity_cfm"])],
                    ["Recommended Standard Rating (CFM)", _fmt(plant["recommended_standard_compressor_cfm"])],
                ],
            ),
            "",
            "## Standard Rating Rule",
            "",
            "- Select the smallest standard compressor rating that is greater than or equal to the required capacity.",
            "- The compressor recommendation is based on the demand air load with the frozen diversity factor.",
        ]
        self.write_markdown(self.paths.deliverables_dir / "Compressor_Recommendation.md", "\n".join(comp_report) + "\n")

        calc_report = [
            "# Air Calculation Report",
            "",
            f"- Engine ID: `AIR-001`",
            f"- Processing Timestamp: `{processing_timestamp}`",
            f"- Architecture Version: `{ARCHITECTURE_VERSION}`",
            f"- Architecture Status: `{ARCHITECTURE_STATUS}`",
            "",
            "## Plant Calculation Summary",
            "",
            _markdown_table(
                ["Metric", "Value"],
                [
                    ["Total Equipment", plant["total_equipment"]],
                    ["Air Records with Numeric Requirement", plant["air_equipment_count"]],
                    ["Records with NULL / Textual Requirement", plant["air_equipment_with_null_requirement"]],
                    ["Shared Equipment", plant["shared_equipment"]],
                    ["Connected Air (CFM)", _fmt(plant["connected_load_cfm"])],
                    ["Demand Air (CFM)", _fmt(plant["demand_load_cfm"])],
                    ["Required Compressor Capacity (CFM)", _fmt(plant["required_compressor_capacity_cfm"])],
                    ["Recommended Standard Compressor (CFM)", _fmt(plant["recommended_standard_compressor_cfm"])],
                    ["Largest Consumer Building", plant["largest_consumer_building_name"]],
                ],
            ),
            "",
            "## Department Summary",
            "",
            _markdown_table(
                ["Department", "Equipment Count", "Connected Air (CFM)", "Demand Air (CFM)"],
                [
                    [item["department_name"], item["equipment_count"], _fmt(item["connected_load_cfm"]), _fmt(item["demand_load_cfm"])]
                    for item in summary["department_summary"]
                ],
            ),
            "",
            "## Calculation Method",
            "",
            "- The engine reads only the frozen PMDB records.",
            "- Numeric CFM and CMH values are converted to a common CFM basis.",
            "- Unknown or textual air requirements remain NULL and are not estimated.",
        ]
        self.write_markdown(self.paths.deliverables_dir / "Air_Calculation_Report.md", "\n".join(calc_report) + "\n")

        validation_report = [
            "# Air Validation Report",
            "",
            _markdown_table(
                ["Check", "Result", "Details"],
                [
                    ["Equipment Count", "PASS" if validation["equipment_count_processed"] == validation["equipment_count_expected"] else "FAIL", f"{validation['equipment_count_processed']} processed"],
                    ["Numeric Air Records", "PASS", f"{validation['air_equipment_processed']} processed"],
                    ["Null / Textual Air Requirements", "PASS", f"{validation['air_equipment_missing_requirement']} retained as NULL"],
                    ["Duplicate Equipment IDs", "PASS" if validation["duplicate_equipment_ids"] == 0 else "FAIL", f"{validation['duplicate_equipment_ids']} duplicates"],
                    ["Building Mapping", "PASS" if validation["missing_building_mapping"] == 0 else "FAIL", f"{validation['missing_building_mapping']} missing links"],
                    ["Negative Values", "PASS" if validation["negative_values"] == 0 else "FAIL", f"{validation['negative_values']} issues"],
                    ["Zero Values", "PASS" if validation["zero_values"] == 0 else "FAIL", f"{validation['zero_values']} issues"],
                    ["Calculation Errors", "PASS" if validation["calculation_errors"] == 0 else "FAIL", f"{validation['calculation_errors']} issues"],
                    ["Overall Validation", validation["validation_status"], "Frozen data sources respected"],
                ],
            ),
            "",
            "## Validation Notes",
            "",
            *[f"- {note}" for note in validation.get("notes", [])],
        ]
        self.write_markdown(self.paths.deliverables_dir / "Air_Validation_Report.md", "\n".join(validation_report) + "\n")


def main() -> LoadResult:
    return AirLoadEngine().run()


if __name__ == "__main__":
    main()
