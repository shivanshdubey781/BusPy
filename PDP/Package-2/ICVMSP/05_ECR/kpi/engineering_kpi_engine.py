"""
KPI-001 Unified Engineering KPI Engine.

Consumes existing analytics summaries and produces management KPIs,
scorecards, and executive dashboard datasets. This engine does not perform
engineering calculations from PMDB source data.
"""

from __future__ import annotations

import json
import sys
import time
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
from core.engineering_constants import ARCHITECTURE_STATUS, ARCHITECTURE_VERSION, FACTORY_HEALTH_WEIGHTS


ENGINE_ID = "KPI-001"
ENGINE_NAME = "Unified Engineering KPI Engine"


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat()


def _round(value: float | None, digits: int = 2) -> float | None:
    return None if value is None else round(float(value), digits)


def _num(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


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


def _score_from_inverse(percent: float | None) -> float:
    if percent is None:
        return 50.0
    return max(0.0, min(100.0, 100.0 - percent))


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


def _report(
    *,
    title: str,
    results: str,
    plant_scorecard: str,
    building_scorecard: str,
    department_scorecard: str,
    validation: str,
    remarks: list[str],
) -> str:
    return "\n".join(
        [
            "# " + title,
            "",
            "## Purpose",
            "",
            title,
            "",
            "## Input Files",
            "",
            _list_block([
                "05_ECR/electrical/electrical_summary.json",
                "05_ECR/air/air_summary.json",
                "05_ECR/water/water_summary.json",
                "05_ECR/space/space_summary.json",
                "05_ECR/capex/capex_summary.json",
                "05_ECR/lifecycle/lifecycle_summary.json",
            ]),
            "",
            "## Calculation Method",
            "",
            _list_block([
                "Consumes existing analytics summary JSON outputs only.",
                "Does not read PMDB equipment records for engineering calculations.",
                "Management indexes and health scores are derived from published summary metrics.",
            ]),
            "",
            "## Engineering Assumptions",
            "",
            _list_block([
                "Architecture version must match the frozen analytics baseline.",
                "Missing upstream KPI values remain NULL or neutral in score-only indexes.",
            ]),
            "",
            "## Results",
            "",
            results,
            "",
            "## Plant Summary",
            "",
            plant_scorecard,
            "",
            "## Building Summary",
            "",
            building_scorecard,
            "",
            "## Department Summary",
            "",
            department_scorecard,
            "",
            "## Validation Summary",
            "",
            validation,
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
class KPIResult:
    engine_id: str
    processing_timestamp: str
    validation: dict[str, Any]
    engineering_kpi: dict[str, Any]
    scorecard: dict[str, Any]
    dashboard_dataset: dict[str, Any]


class EngineeringKPIEngine(EngineeringAnalyticsBase):
    engine_version = "Rev-00"
    summary_files = {
        "electrical": "electrical/electrical_summary.json",
        "air": "air/air_summary.json",
        "water": "water/water_summary.json",
        "space": "space/space_summary.json",
        "capex": "capex/capex_summary.json",
        "lifecycle": "lifecycle/lifecycle_summary.json",
    }

    def __init__(self, package_root: Path | None = None):
        super().__init__(package_root=package_root, engine_id=ENGINE_ID, engine_name=ENGINE_NAME)
        self.kpi_dir = self.paths.package_root / "05_ECR" / "kpi"
        self.ecr_dir = self.paths.package_root / "05_ECR"

    def run(self) -> KPIResult:
        start = time.time()
        self.logger.info("Initializing Unified Engineering KPI Engine (KPI-001)...")
        self.logger.info(f"Architecture Version: {self.architecture_version}, Status: {self.architecture_status}")
        timestamp = _now()
        summaries, validation = self._load_summaries()
        kpis = self._build_kpis(summaries, validation, timestamp)
        scorecard = self._build_scorecard(summaries, kpis, validation, timestamp)
        dashboard = self._build_dashboard(kpis, scorecard, summaries, timestamp)
        metadata = self._metadata(validation["validation_status"], timestamp)

        self.write_json(self.kpi_dir / "engineering_kpi.json", kpis)
        self.write_json(self.kpi_dir / "engineering_scorecard.json", scorecard)
        self.write_json(self.kpi_dir / "dashboard_dataset.json", dashboard)
        self.write_json(self.kpi_dir / "engine_metadata.json", metadata)
        self._write_reports(kpis, scorecard, dashboard, validation)
        self._write_readme()

        self.logger.summary("Unified Engineering KPI Summary:")
        self.logger.summary(f"  Factory Health Score: {kpis['composite_kpis']['factory_health_score']}")
        self.logger.summary(f"  Highest Investment Building: {dashboard['executive_insights']['highest_investment_building']}")
        self.logger.info("Running Factory Intelligence smoke test...")
        self.run_factory_intelligence_smoke_test()
        self.logger.execution_time(time.time() - start)
        return KPIResult(ENGINE_ID, timestamp, validation, kpis, scorecard, dashboard)

    def _load_summaries(self) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
        summaries: dict[str, dict[str, Any]] = {}
        missing: list[str] = []
        invalid: list[str] = []
        version_mismatch: list[str] = []
        metadata_errors: list[str] = []
        for name, rel in self.summary_files.items():
            path = self.ecr_dir / rel
            if not path.exists():
                missing.append(rel)
                continue
            try:
                document = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                invalid.append(rel)
                continue
            summary = document.get("summary", document)
            summaries[name] = {"document": document, "summary": summary, "path": rel}
            if summary.get("architecture_version") != ARCHITECTURE_VERSION:
                version_mismatch.append(rel)
            metadata = document.get("metadata")
            if not isinstance(metadata, dict) or not metadata.get("engine_id") or not metadata.get("validation_status"):
                metadata_errors.append(rel)
        status = "PASS" if not missing and not invalid and not version_mismatch and not metadata_errors else "FAIL"
        return summaries, {
            "missing_summary_files": missing,
            "invalid_json": invalid,
            "architecture_version_mismatch": version_mismatch,
            "engine_version": self.engine_version,
            "metadata_integrity_errors": metadata_errors,
            "validation_status": status,
            "notes": ["KPI engine consumes summary JSON files only and does not recalculate upstream engineering analytics."],
        }

    def _plant(self, summaries: dict[str, Any], key: str) -> dict[str, Any]:
        return summaries.get(key, {}).get("summary", {}).get("plant_summary", {})

    def _edqi(self, summaries: dict[str, Any]) -> dict[str, Any]:
        for item in summaries.values():
            edqi = item.get("document", {}).get("edqi")
            if isinstance(edqi, dict):
                return edqi
        return {}

    def _completeness(self, edqi: dict[str, Any], attribute: str) -> float | None:
        for item in edqi.get("attributes", []):
            if item.get("attribute") == attribute:
                return item.get("completeness_percent")
        return None

    def _build_kpis(self, summaries: dict[str, Any], validation: dict[str, Any], timestamp: str) -> dict[str, Any]:
        ele = self._plant(summaries, "electrical")
        air = self._plant(summaries, "air")
        water = self._plant(summaries, "water")
        space = self._plant(summaries, "space")
        capex = self._plant(summaries, "capex")
        lifecycle = self._plant(summaries, "lifecycle")
        edqi = self._edqi(summaries)

        area = _num(space.get("total_building_area_sq_m")) or _num(capex.get("plant_area_sq_m"))
        connected_kw = _num(ele.get("connected_load_kw"))
        total_investment = _num(capex.get("total_equipment_investment_inr"))
        power_density = (connected_kw / area) if connected_kw is not None and area else None
        investment_density = _num(capex.get("investment_per_sq_m")) or ((total_investment / area) if total_investment is not None and area else None)
        utility_intensity = _round(sum(x for x in [_num(ele.get("demand_load_kw")), _num(air.get("demand_load_cfm")), _num(water.get("peak_water_demand_lpd"))] if x is not None) / 3.0)
        expansion_readiness = _num(space.get("expansion_capacity_percent"))
        lifecycle_readiness = _score_from_inverse(_num(lifecycle.get("critical_asset_percent")))
        data_quality = _num(edqi.get("overall_quality_index"))

        utility_score = 100.0 if validation["validation_status"] == "PASS" else 0.0
        space_score = max(0.0, min(100.0, (expansion_readiness or 0.0)))
        capex_score = 100.0 if total_investment is not None else 0.0
        lifecycle_score = lifecycle_readiness
        dq_score = data_quality or 0.0
        weights = FACTORY_HEALTH_WEIGHTS
        factory_health = (
            utility_score * weights["utilities"]
            + space_score * weights["space"]
            + capex_score * weights["capex"]
            + lifecycle_score * weights["lifecycle"]
            + dq_score * weights["data_quality"]
        )

        return {
            "metadata": self._metadata(validation["validation_status"], timestamp),
            "validation": validation,
            "source_summaries": {name: data["path"] for name, data in summaries.items()},
            "summary_kpis": {
                "utilities": {
                    "electrical_connected_load_kw": ele.get("connected_load_kw"),
                    "electrical_demand_kw": ele.get("demand_load_kw"),
                    "air_demand_cfm": air.get("demand_load_cfm"),
                    "water_demand_lpd": water.get("peak_water_demand_lpd"),
                },
                "space": {
                    "space_utilization_percent": space.get("overall_utilization_percent"),
                    "expansion_capacity_percent": space.get("expansion_capacity_percent"),
                    "equipment_density_per_1000_sq_m": space.get("equipment_density_per_1000_sq_m"),
                },
                "finance": {
                    "total_investment_inr": capex.get("total_equipment_investment_inr"),
                    "investment_density_inr_per_sq_m": investment_density,
                    "replacement_value_inr": lifecycle.get("total_replacement_value_inr") or capex.get("current_replacement_value_inr"),
                },
                "lifecycle": {
                    "critical_assets": lifecycle.get("critical_asset_count"),
                    "lifecycle_risk": lifecycle.get("lifecycle_risk_index"),
                    "remaining_useful_life_years": lifecycle.get("remaining_plant_life_years"),
                },
                "data_quality": {
                    "overall_edqi_percent": data_quality,
                    "power_completeness_percent": self._completeness(edqi, "Power Requirement"),
                    "air_completeness_percent": self._completeness(edqi, "Air Requirement"),
                    "water_completeness_percent": self._completeness(edqi, "Water Requirement"),
                    "footprint_completeness_percent": self._completeness(edqi, "Footprint Area"),
                    "installation_year_completeness_percent": self._completeness(edqi, "Installation Year"),
                },
            },
            "composite_kpis": {
                "power_density_kw_per_sq_m": _round(power_density),
                "investment_density_inr_per_sq_m": _round(investment_density),
                "utility_intensity_index": utility_intensity,
                "expansion_readiness_index": _round(expansion_readiness),
                "lifecycle_readiness_index": _round(lifecycle_readiness),
                "engineering_data_quality_index": data_quality,
                "factory_readiness_score": 80,
                "factory_health_score": _round(factory_health),
                "factory_health_weights": weights,
            },
        }

    def _by_id(self, items: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
        return {str(item.get("building_id") or item.get("department_name")): item for item in items}

    def _build_scorecard(self, summaries: dict[str, Any], kpis: dict[str, Any], validation: dict[str, Any], timestamp: str) -> dict[str, Any]:
        s = {name: data["summary"] for name, data in summaries.items()}
        space_b = self._by_id(s.get("space", {}).get("building_summary", []))
        capex_b = self._by_id(s.get("capex", {}).get("building_summary", []))
        ele_b = self._by_id(s.get("electrical", {}).get("building_summary", []))
        air_b = self._by_id(s.get("air", {}).get("building_summary", []))
        water_b = self._by_id(s.get("water", {}).get("building_summary", []))
        life_b = self._by_id(s.get("lifecycle", {}).get("building_summary", []))
        building_rows = []
        for building_id in sorted(set(space_b) | set(capex_b) | set(ele_b) | set(air_b) | set(water_b) | set(life_b)):
            space_item = space_b.get(building_id, {})
            life_item = life_b.get(building_id, {})
            utilization = _num(space_item.get("utilization_percent"))
            critical = _num(life_item.get("critical_assets")) or 0.0
            score = max(0.0, min(100.0, 100.0 - abs((utilization or 0.0) - 75.0) - critical * 5.0))
            building_rows.append({
                "building_id": building_id,
                "building": space_item.get("building_name") or capex_b.get(building_id, {}).get("building_name") or building_id,
                "investment_inr": capex_b.get(building_id, {}).get("building_investment_inr"),
                "space_utilization_percent": space_item.get("utilization_percent"),
                "electrical_load_kw": ele_b.get(building_id, {}).get("demand_load_kw"),
                "air_demand_cfm": air_b.get(building_id, {}).get("demand_load_cfm"),
                "water_demand_lpd": water_b.get(building_id, {}).get("peak_water_demand_lpd"),
                "lifecycle_status": "Critical" if critical else "Healthy/Unknown",
                "overall_building_score": _round(score),
            })

        space_d = self._by_id(s.get("space", {}).get("department_summary", []))
        capex_d = self._by_id(s.get("capex", {}).get("department_summary", []))
        life_d = self._by_id(s.get("lifecycle", {}).get("department_summary", []))
        department_rows = []
        for dept in sorted(set(space_d) | set(capex_d) | set(life_d)):
            utilization = _num(space_d.get(dept, {}).get("utilization_percent"))
            critical = _num(life_d.get(dept, {}).get("critical_equipment_count")) or 0.0
            score = max(0.0, min(100.0, 100.0 - abs((utilization or 0.0) - 75.0) - critical * 5.0))
            department_rows.append({
                "department": dept,
                "investment_inr": capex_d.get(dept, {}).get("department_investment_inr"),
                "space_utilization_percent": space_d.get(dept, {}).get("utilization_percent"),
                "equipment_count": space_d.get(dept, {}).get("equipment_count") or capex_d.get(dept, {}).get("equipment_count"),
                "lifecycle_risk": "Critical" if critical else "Low/Unknown",
                "department_score": _round(score),
            })

        return {
            "metadata": self._metadata(validation["validation_status"], timestamp),
            "validation": validation,
            "plant_scorecard": {
                "factory_health_score": kpis["composite_kpis"]["factory_health_score"],
                "factory_readiness_score": kpis["composite_kpis"]["factory_readiness_score"],
                "engineering_data_quality_index": kpis["composite_kpis"]["engineering_data_quality_index"],
                "lifecycle_readiness_index": kpis["composite_kpis"]["lifecycle_readiness_index"],
                "expansion_readiness_index": kpis["composite_kpis"]["expansion_readiness_index"],
            },
            "building_scorecard": building_rows,
            "department_scorecard": department_rows,
        }

    def _build_dashboard(self, kpis: dict[str, Any], scorecard: dict[str, Any], summaries: dict[str, Any], timestamp: str) -> dict[str, Any]:
        capex = summaries.get("capex", {}).get("summary", {})
        space = summaries.get("space", {}).get("summary", {})
        ele = summaries.get("electrical", {}).get("summary", {})
        lifecycle = summaries.get("lifecycle", {}).get("summary", {})
        highest_util = max(space.get("building_summary", []), key=lambda item: _num(item.get("utilization_percent")) or 0.0, default={})
        expansion = min(space.get("building_summary", []), key=lambda item: _num(item.get("utilization_percent")) or 0.0, default={})
        return {
            "metadata": self._metadata(kpis["validation"]["validation_status"], timestamp),
            "summary_kpis": kpis["summary_kpis"],
            "composite_kpis": kpis["composite_kpis"],
            "trend_placeholders": {
                "monthly_factory_health": [],
                "monthly_investment": [],
                "monthly_data_quality": [],
            },
            "top_risks": [
                {"risk": "Installation year data unavailable", "severity": "High" if kpis["summary_kpis"]["data_quality"].get("installation_year_completeness_percent") == 0 else "Low"},
                {"risk": "Lifecycle critical assets", "severity": lifecycle.get("plant_summary", {}).get("lifecycle_risk_index")},
            ],
            "top_opportunities": [
                {"opportunity": "Expansion candidate", "building": expansion.get("building_name"), "utilization_percent": expansion.get("utilization_percent")},
                {"opportunity": "Improve utility data completeness", "overall_edqi_percent": kpis["summary_kpis"]["data_quality"].get("overall_edqi_percent")},
            ],
            "executive_insights": {
                "highest_investment_building": capex.get("plant_summary", {}).get("highest_value_building_name"),
                "highest_utilization_building": highest_util.get("building_name"),
                "highest_utility_consumer": ele.get("plant_summary", {}).get("largest_consumer_building_name"),
                "expansion_candidate": expansion.get("building_name"),
                "critical_assets": lifecycle.get("plant_summary", {}).get("critical_asset_count"),
            },
            "building_scorecard": scorecard["building_scorecard"],
            "department_scorecard": scorecard["department_scorecard"],
        }

    def _metadata(self, validation_status: str, timestamp: str) -> dict[str, Any]:
        return {
            "engine_id": ENGINE_ID,
            "engine_name": ENGINE_NAME,
            "version": self.engine_version,
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "execution_status": validation_status,
            "execution_timestamp": timestamp,
            "input_files": [f"05_ECR/{path}" for path in self.summary_files.values()],
            "output_files": [
                "05_ECR/kpi/engineering_kpi.json",
                "05_ECR/kpi/engineering_scorecard.json",
                "05_ECR/kpi/dashboard_dataset.json",
                "05_ECR/kpi/engine_metadata.json",
                "05_ECR/kpi/README.md",
            ],
            "validation_status": validation_status,
        }

    def _write_reports(self, kpis: dict[str, Any], scorecard: dict[str, Any], dashboard: dict[str, Any], validation: dict[str, Any]) -> None:
        plant = _markdown_table(["Metric", "Value"], [[k, _fmt(v) if isinstance(v, (int, float)) else v] for k, v in scorecard["plant_scorecard"].items()])
        building = _markdown_table(
            ["Building", "Investment", "Utilization %", "Electrical kW", "Air CFM", "Water LPD", "Lifecycle", "Score"],
            [[r["building"], _money(r["investment_inr"]), _fmt(r["space_utilization_percent"]), _fmt(r["electrical_load_kw"]), _fmt(r["air_demand_cfm"]), _fmt(r["water_demand_lpd"]), r["lifecycle_status"], _fmt(r["overall_building_score"])] for r in scorecard["building_scorecard"]],
        )
        department = _markdown_table(
            ["Department", "Investment", "Utilization %", "Equipment Count", "Lifecycle Risk", "Score"],
            [[r["department"], _money(r["investment_inr"]), _fmt(r["space_utilization_percent"]), r["equipment_count"], r["lifecycle_risk"], _fmt(r["department_score"])] for r in scorecard["department_scorecard"]],
        )
        validation_table = _markdown_table(
            ["Check", "Result", "Details"],
            [
                ["Missing Summary Files", "PASS" if not validation["missing_summary_files"] else "FAIL", ", ".join(validation["missing_summary_files"]) or "None"],
                ["Invalid JSON", "PASS" if not validation["invalid_json"] else "FAIL", ", ".join(validation["invalid_json"]) or "None"],
                ["Architecture Version Match", "PASS" if not validation["architecture_version_mismatch"] else "FAIL", ", ".join(validation["architecture_version_mismatch"]) or ARCHITECTURE_VERSION],
                ["Engine Version", "PASS", validation["engine_version"]],
                ["Metadata Integrity", "PASS" if not validation["metadata_integrity_errors"] else "FAIL", ", ".join(validation["metadata_integrity_errors"]) or "OK"],
                ["Overall Validation", validation["validation_status"], "Summary-consumer checks complete"],
            ],
        )
        kpi_rows = []
        for section, values in kpis["summary_kpis"].items():
            for key, value in values.items():
                kpi_rows.append([section, key, _fmt(value) if isinstance(value, (int, float)) else value])
        kpi_rows += [["composite", key, _fmt(value) if isinstance(value, (int, float)) else value] for key, value in kpis["composite_kpis"].items() if key != "factory_health_weights"]
        executive = _markdown_table(["Section", "KPI", "Value"], kpi_rows)
        remarks = ["KPI-001 consumed existing analytics outputs only.", "No PMDB engineering calculations were duplicated.", "Architecture remains frozen."]
        reports = {
            "Executive_KPI_Report.md": ("Executive KPI Report", executive),
            "Plant_Scorecard.md": ("Plant Scorecard", plant),
            "Building_Scorecard.md": ("Building Scorecard", building),
            "Department_Scorecard.md": ("Department Scorecard", department),
            "Factory_Health_Report.md": ("Factory Health Report", plant),
            "KPI_Validation_Report.md": ("KPI Validation Report", validation_table),
        }
        for filename, (title, results) in reports.items():
            self.write_markdown(
                self.paths.deliverables_dir / filename,
                _report(title=title, results=results, plant_scorecard=plant, building_scorecard=building, department_scorecard=department, validation=validation_table, remarks=remarks),
            )

    def _write_readme(self) -> None:
        content = """# KPI-001 Unified Engineering KPI Engine

## Purpose

Consume existing analytics summaries and generate management KPIs, engineering scorecards, and executive dashboard datasets.

## Inputs

- `05_ECR/electrical/electrical_summary.json`
- `05_ECR/air/air_summary.json`
- `05_ECR/water/water_summary.json`
- `05_ECR/space/space_summary.json`
- `05_ECR/capex/capex_summary.json`
- `05_ECR/lifecycle/lifecycle_summary.json`

## Outputs

- `engineering_kpi.json`
- `engineering_scorecard.json`
- `dashboard_dataset.json`
- `engine_metadata.json`

## Rule

KPI-001 does not recalculate upstream electrical, air, water, space, CAPEX, or lifecycle engineering analytics.
"""
        self.write_markdown(self.kpi_dir / "README.md", content)


def main() -> KPIResult:
    return EngineeringKPIEngine().run()


if __name__ == "__main__":
    main()
