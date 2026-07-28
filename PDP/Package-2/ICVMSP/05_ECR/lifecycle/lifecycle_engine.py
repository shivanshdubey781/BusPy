"""
LIF-001 Asset Lifecycle Analytics Engine.

Evaluates asset age, remaining useful life, replacement priorities, risk,
and five-year replacement planning from frozen Package-2 baselines.
"""

from __future__ import annotations

import sys
import time
from collections import Counter, defaultdict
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
from core.engineering_constants import LIFECYCLE_REPLACEMENT_THRESHOLDS_PERCENT
from core.engineering_constants import LIFECYCLE_RISK_THRESHOLDS_PERCENT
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
class LifecycleResult:
    engine_id: str
    processing_timestamp: str
    validation: dict[str, Any]
    calculations: dict[str, Any]
    summary: dict[str, Any]


class LifecycleAnalyticsEngine(EngineeringAnalyticsBase):
    engine_version = "Rev-00"

    def __init__(self, package_root: Path | None = None):
        super().__init__(package_root=package_root, engine_id="LIF-001", engine_name="Asset Lifecycle Analytics Engine")
        self.lifecycle_dir = self.paths.package_root / "05_ECR" / "lifecycle"

    def run(self) -> LifecycleResult:
        start_time = time.time()
        self.logger.info("Initializing Asset Lifecycle Analytics Engine (LIF-001)...")
        self.logger.info(f"Architecture Version: {self.architecture_version}, Status: {self.architecture_status}")

        processing_timestamp = _now()
        sources = self.load_sources()
        equipment_records = sources["equipment_records"]
        site_master = sources["site_master"]
        equipment_master = sources["equipment_master"]
        factory_model = sources["factory_model"]
        building_name_map = build_building_name_map(factory_model, equipment_records)
        building_records = self._building_records(site_master, factory_model)

        calculations, validation = self._calculate(equipment_records, building_name_map, processing_timestamp)
        if validation["validation_status"] == "FAIL":
            self.logger.error("Validation failed for lifecycle analytics engine!")
        else:
            self.logger.info(f"Validation status: {validation['validation_status']}")

        edqi_summary = build_edqi_summary(equipment_records, engine_id="EDF-001", source_register="MER-001", building_records=list(building_records.values()))
        write_edqi_outputs(edqi_summary, self.paths.package_root / "05_ECR")

        metadata = self._metadata(validation["validation_status"])
        summary = self._standard_summary(equipment_master, site_master, calculations, validation, edqi_summary, metadata, processing_timestamp)
        payload = {
            "engine_id": "LIF-001",
            "title": "Asset Lifecycle Analytics Engine",
            "revision": self.engine_version,
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "processing_timestamp": processing_timestamp,
            "source_repositories": self._source_repositories(),
            "validation": validation,
            "summary": summary["summary"],
            "calculations": calculations,
        }

        self.write_json(self.lifecycle_dir / "lifecycle_calculations.json", payload)
        self.write_json(self.lifecycle_dir / "lifecycle_summary.json", summary)
        self.write_json(self.lifecycle_dir / "engine_metadata.json", metadata)
        self._write_reports(summary["summary"], calculations, validation, edqi_summary)
        self._write_readme()

        plant = calculations["plant_summary"]
        self.logger.summary("Lifecycle Analytics Summary:")
        self.logger.summary(f"  Average Asset Age: {_fmt(plant['average_asset_age_years'])} years")
        self.logger.summary(f"  Total Replacement Value: {_money(plant['total_replacement_value_inr'])}")
        self.logger.summary(f"  Lifecycle Risk Index: {plant['lifecycle_risk_index']}")
        self.logger.info("Running Factory Intelligence smoke test...")
        self.run_factory_intelligence_smoke_test()
        self.logger.execution_time(time.time() - start_time)

        return LifecycleResult("LIF-001", processing_timestamp, validation, calculations, summary)

    def _building_records(self, site_master: dict[str, Any], factory_model: dict[str, Any]) -> dict[str, dict[str, Any]]:
        records: dict[str, dict[str, Any]] = {}
        for source in (site_master.get("site_objects", []), factory_model.get("objects", [])):
            for item in source:
                object_id = str(item.get("object_id") or "")
                if object_id.startswith("BLD-"):
                    records.setdefault(object_id, item)
        return records

    def _source_repositories(self) -> dict[str, str]:
        return {
            "site_master": "PDP/Package-2/ICVMSP/04_PMDB/site_master.json",
            "equipment_master": "PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json",
            "digital_factory_model": "PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json",
        }

    def _priority(self, replacement_percent: float | None) -> str | None:
        if replacement_percent is None:
            return None
        thresholds = LIFECYCLE_REPLACEMENT_THRESHOLDS_PERCENT
        if replacement_percent < thresholds["healthy_max"]:
            return "Healthy"
        if replacement_percent < thresholds["monitor_max"]:
            return "Monitor"
        if replacement_percent < thresholds["plan_replacement_max"]:
            return "Plan Replacement"
        return "Critical"

    def _risk_index(self, critical_percent: float) -> str:
        thresholds = LIFECYCLE_RISK_THRESHOLDS_PERCENT
        if critical_percent <= thresholds["low_max"]:
            return "Low"
        if critical_percent <= thresholds["medium_max"]:
            return "Medium"
        if critical_percent <= thresholds["high_max"]:
            return "High"
        return "Critical"

    def _calculate(
        self,
        equipment_records: list[dict[str, Any]],
        building_name_map: dict[str, str],
        processing_timestamp: str,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        current_year = datetime.now().year
        equipment_rows: list[dict[str, Any]] = []
        building_totals: dict[str, dict[str, Any]] = defaultdict(lambda: {"ages": [], "remaining": [], "replacement_value": 0.0, "critical": 0, "healthy": 0})
        department_totals: dict[str, dict[str, Any]] = defaultdict(lambda: {"ages": [], "remaining": [], "replacement_value": 0.0, "critical": 0, "equipment_count": 0})
        distribution = Counter()
        replacement_plan: list[dict[str, Any]] = []

        seen_ids: set[str] = set()
        duplicate_equipment = 0
        missing_useful_life = 0
        missing_installation_year = 0
        negative_useful_life = 0
        missing_cost = 0
        total_replacement_value = 0.0
        known_age_count = 0
        ages: list[float] = []
        remaining_values: list[float] = []
        critical_count = 0

        for record in equipment_records:
            equipment_id = str(record.get("equipment_id") or "").strip()
            equipment_name = str(record.get("equipment_name") or "").strip()
            quantity = normalize_number(record.get("quantity"))
            cost = normalize_number(record.get("unit_cost_inr"))
            useful_life = normalize_number(record.get("useful_life_years"))
            installation_year = normalize_number(record.get("installation_year"))
            department = str(record.get("category") or "").strip() or "NULL"
            linked_building_ids = list(record.get("linked_building_ids") or [])
            linked_building_names = list(record.get("linked_building_names") or [])

            if equipment_id in seen_ids:
                duplicate_equipment += 1
            seen_ids.add(equipment_id)
            if is_missing(record.get("useful_life_years")) or useful_life is None:
                missing_useful_life += 1
            if is_missing(record.get("installation_year")) or installation_year is None:
                missing_installation_year += 1
            if useful_life is not None and useful_life < 0:
                negative_useful_life += 1
            if is_missing(record.get("unit_cost_inr")) or cost is None:
                missing_cost += 1

            replacement_value = None if cost is None else cost * (quantity or 0.0)
            if replacement_value is not None:
                total_replacement_value += replacement_value

            asset_age = None
            remaining_life = None
            replacement_percent = None
            if installation_year is not None and useful_life is not None and useful_life > 0:
                asset_age = current_year - installation_year
                remaining_life = useful_life - asset_age
                replacement_percent = (asset_age / useful_life) * 100.0
                ages.append(asset_age)
                remaining_values.append(remaining_life)
                known_age_count += 1

            priority = self._priority(replacement_percent)
            distribution[priority or "Unknown"] += 1
            if priority == "Critical":
                critical_count += 1

            if asset_age is not None and remaining_life is not None and 0 <= remaining_life <= 5:
                replacement_year = current_year + int(max(0, round(remaining_life)))
                replacement_plan.append(
                    {
                        "year": replacement_year,
                        "equipment_id": equipment_id,
                        "equipment_name": equipment_name,
                        "replacement_cost_inr": _round(replacement_value),
                        "department": department,
                        "building": linked_building_names or linked_building_ids,
                        "priority": priority,
                    }
                )

            row = {
                "equipment_id": equipment_id,
                "equipment_name": equipment_name,
                "quantity": quantity,
                "equipment_cost_inr": cost,
                "useful_life_years": useful_life,
                "installation_year": installation_year,
                "asset_age_years": _round(asset_age),
                "remaining_useful_life_years": _round(remaining_life),
                "replacement_percent": _round(replacement_percent),
                "replacement_priority": priority,
                "replacement_value_inr": _round(replacement_value),
                "building": linked_building_names or linked_building_ids,
                "department": department,
                "linked_building_ids": linked_building_ids,
                "linked_building_names": linked_building_names,
                "calculation_status": "CALCULATED" if asset_age is not None else "NULL_INSTALLATION_YEAR_RETAINED",
                "source_row": record.get("source_row"),
                "source_register_id": record.get("source_register_id"),
            }
            equipment_rows.append(row)

            if asset_age is not None:
                department_totals[department]["ages"].append(asset_age)
            if remaining_life is not None:
                department_totals[department]["remaining"].append(remaining_life)
            department_totals[department]["equipment_count"] += 1
            if replacement_value is not None:
                department_totals[department]["replacement_value"] += replacement_value
            if priority == "Critical":
                department_totals[department]["critical"] += 1

            for building_id in linked_building_ids:
                if asset_age is not None:
                    building_totals[building_id]["ages"].append(asset_age)
                if remaining_life is not None:
                    building_totals[building_id]["remaining"].append(remaining_life)
                if replacement_value is not None:
                    building_totals[building_id]["replacement_value"] += replacement_value / len(linked_building_ids)
                if priority == "Critical":
                    building_totals[building_id]["critical"] += 1
                if priority == "Healthy":
                    building_totals[building_id]["healthy"] += 1

        building_summary = [
            {
                "building_id": building_id,
                "building_name": building_name_map.get(building_id, building_id),
                "average_asset_age_years": _round(sum(totals["ages"]) / len(totals["ages"])) if totals["ages"] else None,
                "average_remaining_life_years": _round(sum(totals["remaining"]) / len(totals["remaining"])) if totals["remaining"] else None,
                "replacement_value_due_inr": _round(totals["replacement_value"]),
                "critical_assets": totals["critical"],
                "healthy_assets": totals["healthy"],
            }
            for building_id, totals in sorted(building_totals.items())
        ]
        department_summary = [
            {
                "department_name": department,
                "average_asset_age_years": _round(sum(totals["ages"]) / len(totals["ages"])) if totals["ages"] else None,
                "average_remaining_life_years": _round(sum(totals["remaining"]) / len(totals["remaining"])) if totals["remaining"] else None,
                "critical_equipment_count": totals["critical"],
                "equipment_count": totals["equipment_count"],
                "replacement_value_inr": _round(totals["replacement_value"]),
            }
            for department, totals in sorted(department_totals.items(), key=lambda item: (-item[1]["replacement_value"], item[0]))
        ]
        critical_percent = (critical_count / len(equipment_rows) * 100.0) if equipment_rows else 0.0
        plant_summary = {
            "current_year": current_year,
            "total_equipment": len(equipment_rows),
            "equipment_with_known_age": known_age_count,
            "average_asset_age_years": _round(sum(ages) / len(ages)) if ages else None,
            "remaining_plant_life_years": _round(sum(remaining_values) / len(remaining_values)) if remaining_values else None,
            "total_replacement_value_inr": _round(total_replacement_value),
            "critical_asset_count": critical_count,
            "critical_asset_percent": _round(critical_percent),
            "lifecycle_risk_index": self._risk_index(critical_percent),
            "lifecycle_distribution": dict(distribution),
        }
        validation = {
            "equipment_count_expected": len(equipment_records),
            "equipment_count_processed": len(equipment_rows),
            "missing_useful_life": missing_useful_life,
            "missing_installation_year": missing_installation_year,
            "negative_useful_life": negative_useful_life,
            "duplicate_equipment": duplicate_equipment,
            "missing_cost": missing_cost,
            "validation_status": "PASS" if negative_useful_life == 0 and duplicate_equipment == 0 else "FAIL",
            "notes": [
                "Installation year is required for age and remaining-life calculations.",
                "Unknown installation years remain NULL and are not estimated.",
                "Five-year replacement plan skips assets with unavailable age.",
            ],
        }
        calculations = {
            "engine_id": "LIF-001",
            "processing_timestamp": processing_timestamp,
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "replacement_thresholds_percent": LIFECYCLE_REPLACEMENT_THRESHOLDS_PERCENT,
            "risk_thresholds_percent": LIFECYCLE_RISK_THRESHOLDS_PERCENT,
            "equipment_records": equipment_rows,
            "building_summary": building_summary,
            "department_summary": department_summary,
            "plant_summary": plant_summary,
            "five_year_replacement_plan": sorted(replacement_plan, key=lambda item: (item["year"], item["priority"] or "", item["equipment_id"])),
            "dashboard": {
                "cards": [
                    {"label": "Average Asset Age", "value": plant_summary["average_asset_age_years"]},
                    {"label": "Remaining Plant Life", "value": plant_summary["remaining_plant_life_years"]},
                    {"label": "Total Replacement Value", "value": plant_summary["total_replacement_value_inr"]},
                    {"label": "Critical Asset Count", "value": plant_summary["critical_asset_count"]},
                    {"label": "Lifecycle Risk Index", "value": plant_summary["lifecycle_risk_index"]},
                ],
                "lifecycle_distribution": plant_summary["lifecycle_distribution"],
                "five_year_replacement_plan": sorted(replacement_plan, key=lambda item: (item["year"], item["priority"] or "", item["equipment_id"])),
            },
        }
        return calculations, validation

    def _metadata(self, validation_status: str) -> dict[str, Any]:
        return {
            "engine_id": "LIF-001",
            "engine_name": "Asset Lifecycle Analytics Engine",
            "version": self.engine_version,
            "architecture_version": ARCHITECTURE_VERSION,
            "execution_status": validation_status,
            "execution_timestamp": _now(),
            "input_files": list(self._source_repositories().values()),
            "output_files": [
                "05_ECR/lifecycle/lifecycle_summary.json",
                "05_ECR/lifecycle/lifecycle_calculations.json",
                "05_ECR/lifecycle/engine_metadata.json",
                "05_ECR/lifecycle/README.md",
                "07_Deliverables/Lifecycle_Report.md",
                "07_Deliverables/Building_Lifecycle_Summary.md",
                "07_Deliverables/Department_Lifecycle_Summary.md",
                "07_Deliverables/Replacement_Plan_Report.md",
                "07_Deliverables/Lifecycle_Risk_Report.md",
                "07_Deliverables/Lifecycle_Calculation_Report.md",
                "07_Deliverables/Lifecycle_Validation_Report.md",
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
        summary = {
            "engine_id": "LIF-001",
            "title": "Asset Lifecycle Analytics Engine Summary",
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
            "plant_summary": calculations["plant_summary"],
            "building_summary": calculations["building_summary"],
            "department_summary": calculations["department_summary"],
            "five_year_replacement_plan": calculations["five_year_replacement_plan"],
            "executive_dashboard": calculations["dashboard"],
            "source_repositories": self._source_repositories(),
        }
        return {
            "metadata": metadata,
            "summary": summary,
            "building_summary": calculations["building_summary"],
            "plant_summary": calculations["plant_summary"],
            "validation": validation,
            "edqi": edqi,
        }

    def _report_tables(self, summary: dict[str, Any], validation: dict[str, Any], edqi: dict[str, Any]) -> dict[str, str]:
        building = _markdown_table(
            ["Building", "Avg Age", "Avg Remaining Life", "Replacement Value Due", "Critical Assets", "Healthy Assets"],
            [[item["building_name"], _fmt(item["average_asset_age_years"]), _fmt(item["average_remaining_life_years"]), _money(item["replacement_value_due_inr"]), item["critical_assets"], item["healthy_assets"]] for item in summary["building_summary"]],
        )
        department = _markdown_table(
            ["Department", "Avg Age", "Avg Remaining Life", "Critical Count", "Replacement Value"],
            [[item["department_name"], _fmt(item["average_asset_age_years"]), _fmt(item["average_remaining_life_years"]), item["critical_equipment_count"], _money(item["replacement_value_inr"])] for item in summary["department_summary"]],
        )
        plant = summary["plant_summary"]
        plant_table = _markdown_table(
            ["Metric", "Value"],
            [
                ["Average Asset Age", _fmt(plant["average_asset_age_years"])],
                ["Remaining Plant Life", _fmt(plant["remaining_plant_life_years"])],
                ["Total Replacement Value", _money(plant["total_replacement_value_inr"])],
                ["Critical Asset Count", plant["critical_asset_count"]],
                ["Lifecycle Risk Index", plant["lifecycle_risk_index"]],
                ["Lifecycle Distribution", plant["lifecycle_distribution"]],
            ],
        )
        replacement_plan = _markdown_table(
            ["Year", "Equipment", "Replacement Cost", "Department", "Building", "Priority"],
            [[item["year"], item["equipment_name"], _money(item["replacement_cost_inr"]), item["department"], ", ".join(item["building"]), item["priority"]] for item in summary["five_year_replacement_plan"]],
        )
        validation_table = _markdown_table(
            ["Check", "Result", "Details"],
            [
                ["Missing Useful Life", "PASS", validation["missing_useful_life"]],
                ["Missing Installation Year", "PASS", f"{validation['missing_installation_year']} retained as NULL"],
                ["Negative Useful Life", "PASS" if validation["negative_useful_life"] == 0 else "FAIL", validation["negative_useful_life"]],
                ["Duplicate Equipment", "PASS" if validation["duplicate_equipment"] == 0 else "FAIL", validation["duplicate_equipment"]],
                ["Missing Cost", "PASS", f"{validation['missing_cost']} retained as NULL"],
                ["Overall Validation", validation["validation_status"], "Frozen data sources respected"],
            ],
        )
        edqi_table = _markdown_table(
            ["Attribute", "Known", "Missing", "Completeness %"],
            [[item["attribute"], item["known_values"], item["missing_values"], item["completeness_percent"]] for item in edqi.get("attributes", [])],
        )
        return {"building": building, "department": department, "plant": plant_table, "plan": replacement_plan, "validation": validation_table, "edqi": edqi_table}

    def _write_reports(self, summary: dict[str, Any], calculations: dict[str, Any], validation: dict[str, Any], edqi: dict[str, Any]) -> None:
        tables = self._report_tables(summary, validation, edqi)
        common_input = list(self._source_repositories().values())
        method = [
            "Asset Age = Current Year - Installation Year.",
            "Remaining Useful Life = Useful Life - Asset Age.",
            "Replacement % = Asset Age / Useful Life x 100.",
            "Replacement priority and risk thresholds are read from engineering_constants.py.",
        ]
        assumptions = [
            "Installation year is not estimated.",
            "Unknown age and remaining life values remain NULL.",
            "Five-year replacement plan skips assets with unavailable age.",
        ]
        remarks = ["Lifecycle outputs follow Analytics Standard v1.0 layout.", "Architecture remains frozen."]
        reports = {
            "Lifecycle_Report.md": ("Lifecycle Report", tables["plant"]),
            "Building_Lifecycle_Summary.md": ("Building Lifecycle Summary", tables["building"]),
            "Department_Lifecycle_Summary.md": ("Department Lifecycle Summary", tables["department"]),
            "Replacement_Plan_Report.md": ("Replacement Plan Report", tables["plan"]),
            "Lifecycle_Risk_Report.md": ("Lifecycle Risk Report", tables["plant"]),
            "Lifecycle_Calculation_Report.md": ("Lifecycle Calculation Report", tables["plant"]),
            "Lifecycle_Validation_Report.md": ("Lifecycle Validation Report", tables["validation"]),
        }
        for filename, (title, results) in reports.items():
            self.write_markdown(
                self.paths.deliverables_dir / filename,
                _report_common_sections(
                    purpose=title,
                    input_files=common_input,
                    calculation_method=method,
                    assumptions=assumptions,
                    results=results,
                    building_summary=tables["building"],
                    plant_summary=tables["plant"],
                    validation_summary=tables["validation"],
                    edqi_summary=tables["edqi"],
                    remarks=remarks,
                ),
            )

    def _write_readme(self) -> None:
        content = """# LIF-001 Asset Lifecycle Analytics Engine

## Purpose

Calculate asset lifecycle analytics, replacement priorities, risk index, and five-year replacement planning from frozen Package-2 engineering baselines.

## Inputs

- `PDP/Package-2/ICVMSP/04_PMDB/site_master.json`
- `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`
- `PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json`

## Outputs

- `lifecycle_calculations.json`
- `lifecycle_summary.json`
- `engine_metadata.json`

## Generated Reports

- `Lifecycle_Report.md`
- `Building_Lifecycle_Summary.md`
- `Department_Lifecycle_Summary.md`
- `Replacement_Plan_Report.md`
- `Lifecycle_Risk_Report.md`
- `Lifecycle_Calculation_Report.md`
- `Lifecycle_Validation_Report.md`

## Dependencies

- `core.analytics_base`
- `core.engineering_constants`
- `core.engineering_logger`
- `core.validation`
- `core.edqi`
"""
        self.write_markdown(self.lifecycle_dir / "README.md", content)


def main() -> LifecycleResult:
    return LifecycleAnalyticsEngine().run()


if __name__ == "__main__":
    main()
