"""
CAP-001 Capital Expenditure Analytics Engine.

Reads frozen Package-2 PMDB and Digital Factory Model baselines, evaluates
equipment investment, building and department CAPEX, replacement value, and
dashboard summaries without modifying source repositories.
"""

from __future__ import annotations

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
from core.engineering_constants import CAPEX_INVESTMENT_THRESHOLDS_INR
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


def _money(value: float | int | None) -> str:
    if value is None:
        return "NULL"
    return f"INR {int(round(float(value))):,}"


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
class CapexResult:
    engine_id: str
    processing_timestamp: str
    validation: dict[str, Any]
    calculations: dict[str, Any]
    summary: dict[str, Any]


class CapexAnalyticsEngine(EngineeringAnalyticsBase):
    engine_version = "Rev-00"

    def __init__(self, package_root: Path | None = None):
        super().__init__(package_root=package_root, engine_id="CAP-001", engine_name="Capital Expenditure Analytics Engine")
        self.capex_dir = self.paths.package_root / "05_ECR" / "capex"

    def run(self) -> CapexResult:
        start_time = time.time()
        self.logger.info("Initializing Capital Expenditure Analytics Engine (CAP-001)...")
        self.logger.info(f"Architecture Version: {self.architecture_version}, Status: {self.architecture_status}")

        processing_timestamp = _now()
        sources = self.load_sources()
        equipment_records = sources["equipment_records"]
        site_master = sources["site_master"]
        equipment_master = sources["equipment_master"]
        factory_model = sources["factory_model"]
        building_name_map = build_building_name_map(factory_model, equipment_records)
        building_records = self._building_records(site_master, factory_model)

        calculations, validation = self._calculate(equipment_records, building_records, building_name_map, processing_timestamp)
        validation_status = validation["validation_status"]
        if validation_status == "FAIL":
            self.logger.error("Validation failed for CAPEX analytics engine!")
        else:
            self.logger.info(f"Validation status: {validation_status}")

        edqi_summary = build_edqi_summary(equipment_records, engine_id="EDF-001", source_register="MER-001", building_records=list(building_records.values()))
        write_edqi_outputs(edqi_summary, self.paths.package_root / "05_ECR")

        metadata = self._metadata(validation_status)
        summary = self._standard_summary(
            equipment_master,
            site_master,
            calculations,
            validation,
            edqi_summary,
            metadata,
            processing_timestamp,
        )

        payload = {
            "engine_id": "CAP-001",
            "title": "Capital Expenditure Analytics Engine",
            "revision": self.engine_version,
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "processing_timestamp": processing_timestamp,
            "source_repositories": self._source_repositories(),
            "validation": validation,
            "summary": summary["summary"],
            "calculations": calculations,
        }

        self.write_json(self.capex_dir / "capex_calculations.json", payload)
        self.write_json(self.capex_dir / "capex_summary.json", summary)
        self.write_json(self.capex_dir / "engine_metadata.json", metadata)
        self._write_reports(summary["summary"], calculations, validation, edqi_summary)
        self._write_readme()

        plant = calculations["plant_summary"]
        self.logger.summary("CAPEX Analytics Summary:")
        self.logger.summary(f"  Total Equipment Investment: {_money(plant['total_equipment_investment_inr'])}")
        self.logger.summary(f"  Highest Value Building: {plant['highest_value_building_name']}")
        self.logger.summary(f"  Highest Value Department: {plant['highest_value_department']}")
        self.logger.info("Running Factory Intelligence smoke test...")
        self.run_factory_intelligence_smoke_test()
        self.logger.execution_time(time.time() - start_time)

        return CapexResult("CAP-001", processing_timestamp, validation, calculations, summary)

    def _building_records(self, site_master: dict[str, Any], factory_model: dict[str, Any]) -> dict[str, dict[str, Any]]:
        records: dict[str, dict[str, Any]] = {}
        for item in site_master.get("site_objects", []):
            object_id = str(item.get("object_id") or "")
            if object_id.startswith("BLD-"):
                records[object_id] = item
        for item in factory_model.get("objects", []):
            object_id = str(item.get("object_id") or "")
            if object_id.startswith("BLD-"):
                records.setdefault(object_id, item)
        return records

    def _area_sq_m(self, record: dict[str, Any] | None) -> float | None:
        if not record:
            return None
        value = normalize_number(record.get("area"))
        if value is None:
            metadata = record.get("metadata") or {}
            value = normalize_number(metadata.get("area"))
        return value

    def _classify(self, investment: float) -> str:
        thresholds = CAPEX_INVESTMENT_THRESHOLDS_INR
        if investment <= thresholds["low_max"]:
            return "Low Investment"
        if investment <= thresholds["medium_max"]:
            return "Medium Investment"
        if investment <= thresholds["high_max"]:
            return "High Investment"
        return "Critical Investment"

    def _calculate(
        self,
        equipment_records: list[dict[str, Any]],
        building_records: dict[str, dict[str, Any]],
        building_name_map: dict[str, str],
        processing_timestamp: str,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        equipment_rows: list[dict[str, Any]] = []
        building_totals: dict[str, dict[str, Any]] = defaultdict(lambda: {"equipment_count": 0, "investment_inr": 0.0, "known_cost_count": 0, "equipment": []})
        department_totals: dict[str, dict[str, Any]] = defaultdict(lambda: {"equipment_count": 0, "investment_inr": 0.0, "known_cost_count": 0})

        seen_ids: set[str] = set()
        duplicate_equipment = 0
        missing_cost = 0
        negative_cost = 0
        missing_building = 0
        missing_department = 0
        missing_replacement_inputs = 0
        total_investment = 0.0
        known_cost_count = 0

        for record in equipment_records:
            equipment_id = str(record.get("equipment_id") or "").strip()
            equipment_name = str(record.get("equipment_name") or "").strip()
            department = str(record.get("category") or "").strip()
            quantity = normalize_number(record.get("quantity"))
            cost = normalize_number(record.get("unit_cost_inr"))
            useful_life = normalize_number(record.get("useful_life_years"))
            power = normalize_number(record.get("power_requirement_kw"))
            air = record.get("air_requirement")
            water = record.get("water_requirement")
            footprint_sqft = normalize_number(record.get("floor_space_sqft"))
            footprint_sq_m = footprint_sqft * 0.09290304 if footprint_sqft is not None else None
            linked_building_ids = list(record.get("linked_building_ids") or [])
            linked_building_names = list(record.get("linked_building_names") or [])

            if equipment_id in seen_ids:
                duplicate_equipment += 1
            seen_ids.add(equipment_id)
            if is_missing(record.get("unit_cost_inr")) or cost is None:
                missing_cost += 1
            if cost is not None and cost < 0:
                negative_cost += 1
            if not linked_building_ids:
                missing_building += 1
            if not department:
                missing_department += 1

            investment = None if cost is None else cost * (quantity or 0.0)
            current_replacement_value = investment
            future_replacement_value = None
            if investment is None or useful_life is None:
                missing_replacement_inputs += 1
            if investment is not None:
                total_investment += investment
                known_cost_count += 1

            building_allocations = []
            if linked_building_ids:
                allocation = (investment / len(linked_building_ids)) if investment is not None else None
                for building_id in linked_building_ids:
                    building_totals[building_id]["equipment_count"] += 1
                    building_totals[building_id]["equipment"].append({"equipment_id": equipment_id, "equipment_name": equipment_name, "investment_inr": investment})
                    if allocation is not None:
                        building_totals[building_id]["investment_inr"] += allocation
                        building_totals[building_id]["known_cost_count"] += 1
                    building_allocations.append(
                        {
                            "building_id": building_id,
                            "building_name": building_name_map.get(building_id, building_id),
                            "allocated_investment_inr": _round(allocation),
                        }
                    )

            department_name = department or "NULL"
            department_totals[department_name]["equipment_count"] += 1
            if investment is not None:
                department_totals[department_name]["investment_inr"] += investment
                department_totals[department_name]["known_cost_count"] += 1

            equipment_rows.append(
                {
                    "equipment_id": equipment_id,
                    "equipment_name": equipment_name,
                    "equipment_cost_inr": cost,
                    "quantity": quantity,
                    "building": linked_building_names or linked_building_ids,
                    "department": department or None,
                    "useful_life_years": useful_life,
                    "power_kw": power,
                    "air_requirement": air,
                    "water_requirement": water,
                    "footprint_area_sq_m": _round(footprint_sq_m),
                    "investment_inr": _round(investment),
                    "current_replacement_value_inr": _round(current_replacement_value),
                    "future_replacement_value_inr": future_replacement_value,
                    "linked_building_ids": linked_building_ids,
                    "linked_building_names": linked_building_names,
                    "building_allocations": building_allocations,
                    "source_row": record.get("source_row"),
                    "source_register_id": record.get("source_register_id"),
                    "calculation_status": "CALCULATED" if investment is not None else "NULL_COST_RETAINED",
                }
            )

        building_summary = []
        total_building_area = 0.0
        for building_id, totals in sorted(building_totals.items()):
            area = self._area_sq_m(building_records.get(building_id))
            if area is not None:
                total_building_area += area
            investment = totals["investment_inr"]
            most_expensive = max(totals["equipment"], key=lambda item: float(item["investment_inr"] or 0.0), default={})
            building_summary.append(
                {
                    "building_id": building_id,
                    "building_name": building_name_map.get(building_id, building_id),
                    "equipment_count": totals["equipment_count"],
                    "building_investment_inr": _round(investment),
                    "average_equipment_cost_inr": _round(investment / totals["known_cost_count"]) if totals["known_cost_count"] else None,
                    "most_expensive_equipment": most_expensive.get("equipment_name"),
                    "most_expensive_equipment_id": most_expensive.get("equipment_id"),
                    "most_expensive_equipment_investment_inr": _round(most_expensive.get("investment_inr")),
                    "building_area_sq_m": _round(area),
                    "investment_density_inr_per_sq_m": _round(investment / area) if area else None,
                    "capex_classification": self._classify(investment),
                }
            )

        department_summary = []
        plant_floor_area = sum(item["footprint_area_sq_m"] or 0.0 for item in equipment_rows)
        for department, totals in sorted(department_totals.items(), key=lambda item: (-item[1]["investment_inr"], item[0])):
            area = sum((row["footprint_area_sq_m"] or 0.0) for row in equipment_rows if (row["department"] or "NULL") == department)
            investment = totals["investment_inr"]
            department_summary.append(
                {
                    "department_name": department,
                    "department_investment_inr": _round(investment),
                    "equipment_count": totals["equipment_count"],
                    "average_equipment_cost_inr": _round(investment / totals["known_cost_count"]) if totals["known_cost_count"] else None,
                    "footprint_area_sq_m": _round(area),
                    "investment_density_inr_per_sq_m": _round(investment / area) if area else None,
                }
            )

        highest_building = max(building_summary, key=lambda item: float(item["building_investment_inr"] or 0.0), default={})
        highest_department = max(department_summary, key=lambda item: float(item["department_investment_inr"] or 0.0), default={})
        plant_summary = {
            "total_equipment": len(equipment_rows),
            "equipment_with_known_cost": known_cost_count,
            "equipment_with_missing_cost": missing_cost,
            "total_equipment_investment_inr": _round(total_investment),
            "average_equipment_cost_inr": _round(total_investment / known_cost_count) if known_cost_count else None,
            "highest_value_building_id": highest_building.get("building_id"),
            "highest_value_building_name": highest_building.get("building_name"),
            "highest_value_building_investment_inr": highest_building.get("building_investment_inr"),
            "highest_value_department": highest_department.get("department_name"),
            "highest_value_department_investment_inr": highest_department.get("department_investment_inr"),
            "average_investment_per_equipment_inr": _round(total_investment / len(equipment_rows)) if equipment_rows else None,
            "plant_area_sq_m": _round(total_building_area),
            "equipment_footprint_area_sq_m": _round(plant_floor_area),
            "investment_per_sq_m": _round(total_investment / total_building_area) if total_building_area else None,
            "current_replacement_value_inr": _round(total_investment),
            "future_replacement_value_inr": None,
        }

        validation = {
            "equipment_count_expected": len(equipment_records),
            "equipment_count_processed": len(equipment_rows),
            "missing_cost": missing_cost,
            "negative_cost": negative_cost,
            "duplicate_equipment": duplicate_equipment,
            "missing_building": missing_building,
            "missing_department": missing_department,
            "missing_replacement_inputs": missing_replacement_inputs,
            "validation_status": "PASS" if negative_cost == 0 and duplicate_equipment == 0 and missing_building == 0 and missing_department == 0 else "FAIL",
            "notes": [
                "Investment is Equipment Cost x Quantity.",
                "Unknown costs and future replacement values remain NULL and are not estimated.",
                "Shared equipment investment is split equally across linked buildings for building CAPEX.",
            ],
        }

        calculations = {
            "engine_id": "CAP-001",
            "processing_timestamp": processing_timestamp,
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "classification_thresholds_inr": CAPEX_INVESTMENT_THRESHOLDS_INR,
            "equipment_records": equipment_rows,
            "building_summary": building_summary,
            "department_summary": department_summary,
            "plant_summary": plant_summary,
            "dashboard": {
                "top_10_costliest_equipment": sorted(equipment_rows, key=lambda item: float(item["investment_inr"] or 0.0), reverse=True)[:10],
                "top_10_costliest_buildings": sorted(building_summary, key=lambda item: float(item["building_investment_inr"] or 0.0), reverse=True)[:10],
                "top_departments_by_investment": department_summary[:10],
            },
        }
        return calculations, validation

    def _source_repositories(self) -> dict[str, str]:
        return {
            "site_master": "PDP/Package-2/ICVMSP/04_PMDB/site_master.json",
            "equipment_master": "PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json",
            "digital_factory_model": "PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json",
        }

    def _metadata(self, validation_status: str) -> dict[str, Any]:
        return {
            "engine_id": "CAP-001",
            "engine_name": "Capital Expenditure Analytics Engine",
            "version": self.engine_version,
            "architecture_version": ARCHITECTURE_VERSION,
            "execution_status": validation_status,
            "execution_timestamp": _now(),
            "input_files": list(self._source_repositories().values()),
            "output_files": [
                "05_ECR/capex/capex_summary.json",
                "05_ECR/capex/capex_calculations.json",
                "05_ECR/capex/engine_metadata.json",
                "05_ECR/capex/README.md",
                "07_Deliverables/CAPEX_Report.md",
                "07_Deliverables/Building_CAPEX_Summary.md",
                "07_Deliverables/Department_CAPEX_Summary.md",
                "07_Deliverables/Replacement_Value_Report.md",
                "07_Deliverables/CAPEX_Validation_Report.md",
                "07_Deliverables/CAPEX_Calculation_Report.md",
            ],
            "validation_status": validation_status,
        }

    def _standard_summary(
        self,
        equipment_master: dict[str, Any],
        site_master: dict[str, Any],
        calculations: dict[str, Any],
        validation: dict[str, Any],
        edqi: dict[str, Any],
        metadata: dict[str, Any],
        processing_timestamp: str,
    ) -> dict[str, Any]:
        plant = calculations["plant_summary"]
        summary = {
            "engine_id": "CAP-001",
            "title": "Capital Expenditure Analytics Engine Summary",
            "revision": self.engine_version,
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "processing_timestamp": processing_timestamp,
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
                    {"label": "Total Equipment Investment", "value": plant["total_equipment_investment_inr"]},
                    {"label": "Average Equipment Cost", "value": plant["average_equipment_cost_inr"]},
                    {"label": "Highest Value Building", "value": plant["highest_value_building_name"]},
                    {"label": "Highest Value Department", "value": plant["highest_value_department"]},
                    {"label": "Investment per sq.m", "value": plant["investment_per_sq_m"]},
                ],
                "chart_data": calculations["dashboard"],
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

    def _tables(self, summary: dict[str, Any], validation: dict[str, Any], edqi: dict[str, Any]) -> tuple[str, str, str, str]:
        building_summary = _markdown_table(
            ["Building", "Equipment Count", "Investment", "Avg Cost", "Most Expensive Equipment", "Density (INR/sq.m)", "Class"],
            [
                [
                    item["building_name"],
                    item["equipment_count"],
                    _money(item["building_investment_inr"]),
                    _money(item["average_equipment_cost_inr"]),
                    item["most_expensive_equipment"],
                    _fmt(item["investment_density_inr_per_sq_m"]),
                    item["capex_classification"],
                ]
                for item in summary.get("building_summary", [])
            ],
        )
        department_summary = _markdown_table(
            ["Department", "Equipment Count", "Investment", "Avg Cost", "Density (INR/sq.m)"],
            [
                [
                    item["department_name"],
                    item["equipment_count"],
                    _money(item["department_investment_inr"]),
                    _money(item["average_equipment_cost_inr"]),
                    _fmt(item["investment_density_inr_per_sq_m"]),
                ]
                for item in summary.get("department_summary", [])
            ],
        )
        plant = summary["plant_summary"]
        plant_summary = _markdown_table(
            ["Metric", "Value"],
            [
                ["Total Equipment Investment", _money(plant["total_equipment_investment_inr"])],
                ["Average Equipment Cost", _money(plant["average_equipment_cost_inr"])],
                ["Highest Value Building", plant["highest_value_building_name"]],
                ["Highest Value Department", plant["highest_value_department"]],
                ["Average Investment per Equipment", _money(plant["average_investment_per_equipment_inr"])],
                ["Investment per sq.m", _fmt(plant["investment_per_sq_m"])],
                ["Current Replacement Value", _money(plant["current_replacement_value_inr"])],
                ["Future Replacement Value", _money(plant["future_replacement_value_inr"])],
            ],
        )
        validation_summary = _markdown_table(
            ["Check", "Result", "Details"],
            [
                ["Missing Cost", "PASS", f"{validation['missing_cost']} retained as NULL"],
                ["Negative Cost", "PASS" if validation["negative_cost"] == 0 else "FAIL", validation["negative_cost"]],
                ["Duplicate Equipment", "PASS" if validation["duplicate_equipment"] == 0 else "FAIL", validation["duplicate_equipment"]],
                ["Missing Building", "PASS" if validation["missing_building"] == 0 else "FAIL", validation["missing_building"]],
                ["Missing Department", "PASS" if validation["missing_department"] == 0 else "FAIL", validation["missing_department"]],
                ["Overall Validation", validation["validation_status"], "Frozen data sources respected"],
            ],
        )
        edqi_summary = _markdown_table(
            ["Attribute", "Known", "Missing", "Completeness %"],
            [[item["attribute"], item["known_values"], item["missing_values"], item["completeness_percent"]] for item in edqi.get("attributes", [])],
        )
        return building_summary, department_summary, plant_summary, validation_summary + "\n\n" + edqi_summary

    def _write_reports(self, summary: dict[str, Any], calculations: dict[str, Any], validation: dict[str, Any], edqi: dict[str, Any]) -> None:
        building_summary, department_summary, plant_summary, validation_edqi = self._tables(summary, validation, edqi)
        validation_summary, edqi_summary = validation_edqi.split("\n\n", 1)
        common_input = list(self._source_repositories().values())
        common_method = [
            "Investment is calculated as Equipment Cost x Quantity.",
            "Building investment allocates shared equipment equally across linked buildings.",
            "Investment density is calculated as Investment / Area.",
            "Future replacement values remain NULL where no escalation basis exists.",
        ]
        assumptions = [
            "All values are read from frozen PMDB and Digital Factory Model baselines.",
            "Unknown values remain NULL and are not estimated.",
            "Cost unit is Indian Rupees.",
        ]
        remarks = ["CAPEX outputs follow Utility Analytics Standard v1.0 layout.", "Architecture remains frozen."]

        reports = {
            "CAPEX_Report.md": (summary["executive_dashboard"]["chart_data"], "CAPEX Report", _markdown_table(
                ["Metric", "Value"],
                [
                    ["Total Equipment Investment", _money(summary["plant_summary"]["total_equipment_investment_inr"])],
                    ["Highest Value Building", summary["plant_summary"]["highest_value_building_name"]],
                    ["Highest Value Department", summary["plant_summary"]["highest_value_department"]],
                    ["Top Equipment Count", len(calculations["dashboard"]["top_10_costliest_equipment"])],
                ],
            )),
            "Building_CAPEX_Summary.md": ({}, "Building CAPEX Summary", building_summary),
            "Department_CAPEX_Summary.md": ({}, "Department CAPEX Summary", department_summary),
            "Replacement_Value_Report.md": ({}, "Replacement Value Report", _markdown_table(
                ["Metric", "Value"],
                [
                    ["Current Replacement Value", _money(summary["plant_summary"]["current_replacement_value_inr"])],
                    ["Future Replacement Value", _money(summary["plant_summary"]["future_replacement_value_inr"])],
                    ["Records with Missing Replacement Inputs", validation["missing_replacement_inputs"]],
                ],
            )),
            "CAPEX_Validation_Report.md": ({}, "CAPEX Validation Report", validation_summary),
            "CAPEX_Calculation_Report.md": ({}, "CAPEX Calculation Report", plant_summary),
        }
        for filename, (_, title, results) in reports.items():
            self.write_markdown(
                self.paths.deliverables_dir / filename,
                _report_common_sections(
                    purpose=title,
                    input_files=common_input,
                    calculation_method=common_method,
                    assumptions=assumptions,
                    results=results,
                    building_summary=building_summary,
                    plant_summary=plant_summary,
                    validation_summary=validation_summary,
                    edqi_summary=edqi_summary,
                    remarks=remarks,
                ),
            )

    def _write_readme(self) -> None:
        content = """# CAP-001 Capital Expenditure Analytics Engine

## Purpose

Calculate and report capital expenditure analytics from the frozen Package-2 engineering baselines.

## Inputs

- `PDP/Package-2/ICVMSP/04_PMDB/site_master.json`
- `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`
- `PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json`

## Outputs

- `capex_calculations.json`
- `capex_summary.json`
- `engine_metadata.json`

## Generated Reports

- `CAPEX_Report.md`
- `Building_CAPEX_Summary.md`
- `Department_CAPEX_Summary.md`
- `Replacement_Value_Report.md`
- `CAPEX_Validation_Report.md`
- `CAPEX_Calculation_Report.md`

## Dependencies

- `core.analytics_base`
- `core.engineering_constants`
- `core.engineering_logger`
- `core.validation`
- `core.edqi`
"""
        self.write_markdown(self.capex_dir / "README.md", content)


def main() -> CapexResult:
    return CapexAnalyticsEngine().run()


if __name__ == "__main__":
    main()
