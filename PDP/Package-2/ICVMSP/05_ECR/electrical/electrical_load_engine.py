"""
ELE-001 Electrical Load Engine.

Calculation and reporting only.
Reads the frozen Package-2 engineering baselines and generates reusable
electrical analytics outputs without modifying the source repositories.
"""

from __future__ import annotations

import json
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
from core.engineering_constants import ARCHITECTURE_STATUS, ARCHITECTURE_VERSION
from core.engineering_constants import DEFAULT_DIVERSITY_FACTOR as CORE_DIVERSITY_FACTOR
from core.engineering_constants import DG_POWER_FACTOR as CORE_DG_POWER_FACTOR
from core.engineering_constants import ELECTRICAL_STANDARD_DG_RATINGS
from core.engineering_constants import ELECTRICAL_STANDARD_TRANSFORMER_RATINGS
from core.engineering_constants import TRANSFORMER_POWER_FACTOR as CORE_TRANSFORMER_POWER_FACTOR
from core.validation import build_building_lookup, build_building_name_map, normalize_number
from engine.factory_intelligence import FactoryIntelligenceEngine, FactoryIntelligenceInputPipeline


DEFAULT_DIVERSITY_FACTOR = CORE_DIVERSITY_FACTOR
TRANSFORMER_POWER_FACTOR = CORE_TRANSFORMER_POWER_FACTOR
DG_POWER_FACTOR = CORE_DG_POWER_FACTOR

STANDARD_TRANSFORMER_RATINGS = ELECTRICAL_STANDARD_TRANSFORMER_RATINGS
STANDARD_DG_RATINGS = ELECTRICAL_STANDARD_DG_RATINGS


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


def _round(value: float | None, digits: int = 2) -> float | None:
    if value is None:
        return None
    return round(float(value), digits)


def _fmt(value: float | int | None, digits: int = 2) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, int):
        return f"{value}"
    text = f"{float(value):,.{digits}f}"
    if digits > 0:
        text = text.rstrip("0").rstrip(".")
    return text


def _fmt_currency(value: float | int | None) -> str:
    if value is None:
        return "NULL"
    return f"INR {int(round(float(value))):,}"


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


def _building_name_map(model: dict[str, Any], equipment_records: list[dict[str, Any]] | None = None) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for record in equipment_records or []:
        linked_ids = list(record.get("linked_building_ids") or [])
        linked_names = list(record.get("linked_building_names") or [])
        for building_id, building_name in zip(linked_ids, linked_names):
            if building_id and building_name and building_id not in mapping:
                mapping[building_id] = building_name
    for item in model.get("objects", []):
        if str(item.get("object_id", "")).startswith("BLD-"):
            mapping.setdefault(
                item["object_id"],
                (
                item.get("metadata", {}).get("label")
                or item.get("object_name")
                or item.get("object_type")
                or item["object_id"]
                ),
            )
    return mapping


def _building_lookup_from_site(site_master: dict[str, Any]) -> dict[str, dict[str, Any]]:
    lookup: dict[str, dict[str, Any]] = {}
    for item in site_master.get("site_objects", []):
        if item.get("object_id", "").startswith("SITE-"):
            continue
        lookup[item["object_id"]] = item
    return lookup


@dataclass(frozen=True)
class LoadResult:
    engine_id: str
    processing_timestamp: str
    diversity_factor: float
    transformer_power_factor: float
    dg_power_factor: float
    source_paths: dict[str, str]
    validation: dict[str, Any]
    calculations: dict[str, Any]
    summary: dict[str, Any]


class ElectricalLoadEngine(EngineeringAnalyticsBase):
    def __init__(self, package_root: Path | None = None):
        super().__init__(package_root=package_root, engine_id="ELE-001", engine_name="Electrical Load Engine")
        self.electrical_dir = self.paths.package_root / "05_ECR" / "electrical"

    def run(self) -> LoadResult:
        import time
        start_time = time.time()
        self.logger.info("Initializing Electrical Load Engine (ELE-001)...")
        self.logger.info(f"Architecture Version: {self.architecture_version}, Status: {self.architecture_status}")
        
        processing_timestamp = _now()
        self.logger.info("Loading engineering baseline data sources...")
        sources = self.load_sources()
        site_master = sources["site_master"]
        equipment_master = sources["equipment_master"]
        digital_factory_model = sources["factory_model"]
        equipment_records = sources["equipment_records"]
        building_name_map = sources["building_name_map"]
        building_lookup = sources["building_lookup"]
        self.logger.info(f"Loaded {len(equipment_records)} equipment records successfully.")

        self.logger.info("Executing electrical load calculations...")
        calculations, validation = self._calculate(
            equipment_records,
            building_name_map,
            building_lookup,
            processing_timestamp,
        )

        val_status = validation.get("validation_status", "PASS")
        if val_status == "FAIL":
            self.logger.error("Validation failed for electrical load engine!")
        else:
            self.logger.info(f"Validation status: {val_status}")

        if validation.get("duplicate_equipment_ids", 0) > 0:
            self.logger.warning(f"Found {validation['duplicate_equipment_ids']} duplicate equipment IDs!")
        if validation.get("negative_values", 0) > 0:
            self.logger.warning(f"Found {validation['negative_values']} records with negative values!")
        if validation.get("zero_values", 0) > 0:
            self.logger.warning(f"Found {validation['zero_values']} records with zero values!")

        summary = self._build_summary(
            equipment_master=equipment_master,
            site_master=site_master,
            building_name_map=building_name_map,
            calculations=calculations,
            validation=validation,
            processing_timestamp=processing_timestamp,
        )

        payload = {
            "engine_id": "ELE-001",
            "title": "Electrical Load Engine",
            "revision": "Rev-00",
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "processing_timestamp": processing_timestamp,
            "diversity_factor": DEFAULT_DIVERSITY_FACTOR,
            "transformer_power_factor": TRANSFORMER_POWER_FACTOR,
            "dg_power_factor": DG_POWER_FACTOR,
            "source_repositories": {
                "site_master": str((self.paths.pmdb_dir / "site_master.json").relative_to(self.paths.package_root)).replace("\\", "/"),
                "equipment_master": str((self.paths.pmdb_dir / "equipment_master.json").relative_to(self.paths.package_root)).replace("\\", "/"),
                "digital_factory_model": str((self.paths.exports_dir / "Digital_Factory_Model.json").relative_to(self.paths.package_root)).replace("\\", "/"),
            },
            "validation": validation,
            "summary": summary,
            "calculations": calculations,
        }

        self.logger.info("Saving initial calculation outputs...")
        self.write_json(self.electrical_dir / "electrical_calculations.json", payload)
        self.write_json(self.electrical_dir / "electrical_summary.json", summary)

        self.logger.info("Writing preliminary engineering reports...")
        self._write_reports(summary, calculations, validation, processing_timestamp)

        self.logger.info("Running standardization pass...")
        from standardize_analytics_outputs import standardize_engine
        standardize_engine("ELE-001")
        self.logger.info("Standardization pass complete.")

        plant = summary["plant_summary"]
        self.logger.summary("Electrical Analytics Summary:")
        self.logger.summary(f"  Total Equipment: {plant['total_equipment']}")
        self.logger.summary(f"  Connected Load: {plant['connected_load_kw']} kW")
        self.logger.summary(f"  Demand Load: {plant['demand_load_kw']} kW")
        self.logger.summary(f"  Recommended Transformer: {plant['recommended_transformer_rating_kva']} kVA")
        self.logger.summary(f"  Recommended DG: {plant['recommended_dg_rating_kva']} kVA")

        self.logger.info("Running Factory Intelligence smoke test...")
        self.run_factory_intelligence_smoke_test()

        elapsed = time.time() - start_time
        self.logger.execution_time(elapsed)

        return LoadResult(
            engine_id="ELE-001",
            processing_timestamp=processing_timestamp,
            diversity_factor=DEFAULT_DIVERSITY_FACTOR,
            transformer_power_factor=TRANSFORMER_POWER_FACTOR,
            dg_power_factor=DG_POWER_FACTOR,
            source_paths=payload["source_repositories"],
            validation=validation,
            calculations=calculations,
            summary=summary,
        )

    def _calculate(
        self,
        equipment_records: list[dict[str, Any]],
        building_name_map: dict[str, str],
        building_lookup: dict[str, dict[str, Any]],
        processing_timestamp: str,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        equipment_rows: list[dict[str, Any]] = []
        department_totals: dict[str, dict[str, Any]] = defaultdict(lambda: {
            "equipment_count": 0,
            "connected_load_kw": 0.0,
            "demand_load_kw": 0.0,
        })
        building_totals: dict[str, dict[str, Any]] = defaultdict(lambda: {
            "equipment_count": 0,
            "connected_load_kw": 0.0,
            "demand_load_kw": 0.0,
        })

        equipment_ids: list[str] = []
        missing_power_ids: list[str] = []
        duplicate_ids = 0
        negative_values = 0
        zero_values = 0
        calculation_errors = 0
        missing_building_links = 0
        shared_equipment = 0
        powered_records = 0
        plant_connected_load = 0.0

        seen_ids: set[str] = set()

        for record in equipment_records:
            equipment_id = str(record.get("equipment_id") or "").strip()
            equipment_name = str(record.get("equipment_name") or "").strip()
            category = str(record.get("category") or "Unknown").strip() or "Unknown"
            area_building = str(record.get("area_building") or "").strip() or "NULL"
            quantity = _normalize_number(record.get("quantity"))
            power_requirement = _normalize_number(record.get("power_requirement_kw"))
            linked_building_ids = list(record.get("linked_building_ids") or [])
            linked_building_names = list(record.get("linked_building_names") or [])

            if equipment_id in seen_ids:
                duplicate_ids += 1
            seen_ids.add(equipment_id)
            equipment_ids.append(equipment_id)

            if quantity is not None and quantity < 0:
                negative_values += 1
            if power_requirement is not None and power_requirement < 0:
                negative_values += 1
            if quantity == 0 or power_requirement == 0:
                zero_values += 1
            if not linked_building_ids:
                missing_building_links += 1

            if power_requirement is None:
                missing_power_ids.append(equipment_id)
                connected_load = None
                demand_load = None
            else:
                connected_load = (quantity or 0.0) * power_requirement
                demand_load = connected_load * DEFAULT_DIVERSITY_FACTOR
                plant_connected_load += connected_load
                powered_records += 1

            building_allocations = []
            if linked_building_ids:
                for building_id in linked_building_ids:
                    building_totals[building_id]["equipment_count"] += 1
            if connected_load is not None:
                if linked_building_ids:
                    if len(linked_building_ids) > 1:
                        shared_equipment += 1
                    split_load = connected_load / len(linked_building_ids)
                    split_demand = demand_load / len(linked_building_ids)
                    for building_id in linked_building_ids:
                        building_name = building_name_map.get(building_id) or next(
                            (name for bid, name in zip(linked_building_ids, linked_building_names) if bid == building_id),
                            building_id,
                        )
                        building_allocations.append(
                            {
                                "building_id": building_id,
                                "building_name": building_name,
                                "allocated_connected_load_kw": _round(split_load),
                                "allocated_demand_load_kw": _round(split_demand),
                            }
                        )
                        building_totals[building_id]["connected_load_kw"] += split_load
                        building_totals[building_id]["demand_load_kw"] += split_demand
                else:
                    calculation_errors += 1

            department = category
            if connected_load is not None:
                department_totals[department]["connected_load_kw"] += connected_load
                department_totals[department]["demand_load_kw"] += demand_load or 0.0
            department_totals[department]["equipment_count"] += 1

            equipment_rows.append(
                {
                    "equipment_id": equipment_id,
                    "equipment_name": equipment_name,
                    "category": category,
                    "area_building": area_building,
                    "quantity": quantity,
                    "power_requirement_kw": power_requirement,
                    "connected_load_kw": _round(connected_load),
                    "demand_load_kw": _round(demand_load),
                    "demand_factor": DEFAULT_DIVERSITY_FACTOR if connected_load is not None else None,
                    "linked_building_ids": linked_building_ids,
                    "linked_building_names": linked_building_names,
                    "building_allocations": building_allocations,
                    "source_row": record.get("source_row"),
                    "source_register_id": record.get("source_register_id"),
                    "calculation_status": "CALCULATED" if connected_load is not None else "NULL_POWER_RETAINED",
                }
            )

        building_summary_rows = []
        for building_id, totals in sorted(building_totals.items()):
            building_summary_rows.append(
                {
                    "building_id": building_id,
                    "building_name": building_name_map.get(building_id, building_id),
                    "equipment_count": totals["equipment_count"],
                    "connected_load_kw": _round(totals["connected_load_kw"]),
                    "demand_load_kw": _round(totals["demand_load_kw"]),
                    "transformer_allocation": "Future",
                    "remarks": "Shared equipment allocated equally across linked buildings.",
                }
            )

        department_summary_rows = []
        for department, totals in sorted(department_totals.items(), key=lambda item: (-item[1]["connected_load_kw"], item[0])):
            department_summary_rows.append(
                {
                    "department_name": department,
                    "equipment_count": totals["equipment_count"],
                    "connected_load_kw": _round(totals["connected_load_kw"]),
                    "demand_load_kw": _round(totals["demand_load_kw"]),
                }
            )

        plant_summary = {
            "total_equipment": len(equipment_rows),
            "powered_equipment": powered_records,
            "equipment_with_missing_power": len(missing_power_ids),
            "shared_equipment": shared_equipment,
            "connected_load_kw": _round(plant_connected_load),
            "demand_load_kw": _round(plant_connected_load * DEFAULT_DIVERSITY_FACTOR),
            "required_transformer_kva": _round((plant_connected_load * DEFAULT_DIVERSITY_FACTOR) / TRANSFORMER_POWER_FACTOR),
            "recommended_transformer_rating_kva": _next_standard_rating(
                (plant_connected_load * DEFAULT_DIVERSITY_FACTOR) / TRANSFORMER_POWER_FACTOR,
                STANDARD_TRANSFORMER_RATINGS,
            ),
            "required_dg_kva": _round((plant_connected_load * DEFAULT_DIVERSITY_FACTOR) / DG_POWER_FACTOR),
            "recommended_dg_rating_kva": _next_standard_rating(
                (plant_connected_load * DEFAULT_DIVERSITY_FACTOR) / DG_POWER_FACTOR,
                STANDARD_DG_RATINGS,
            ),
            "largest_consumer_building_id": None,
            "largest_consumer_building_name": None,
            "largest_consumer_connected_load_kw": None,
            "largest_consumer_demand_load_kw": None,
        }

        if building_summary_rows:
            largest = max(building_summary_rows, key=lambda item: float(item["connected_load_kw"] or 0.0))
            plant_summary["largest_consumer_building_id"] = largest["building_id"]
            plant_summary["largest_consumer_building_name"] = largest["building_name"]
            plant_summary["largest_consumer_connected_load_kw"] = largest["connected_load_kw"]
            plant_summary["largest_consumer_demand_load_kw"] = largest["demand_load_kw"]

        validation = {
            "equipment_count_expected": len(equipment_records),
            "equipment_count_processed": len(equipment_rows),
            "equipment_with_missing_power": len(missing_power_ids),
            "duplicate_equipment_ids": duplicate_ids,
            "missing_building_mapping": missing_building_links,
            "negative_values": negative_values,
            "zero_values": zero_values,
            "calculation_errors": calculation_errors,
            "shared_equipment": shared_equipment,
            "validation_status": "PASS"
            if duplicate_ids == 0 and missing_building_links == 0 and negative_values == 0 and calculation_errors == 0
            else "FAIL",
            "notes": [
                "Unknown power values were retained as NULL and excluded from connected-load math.",
                "Shared equipment was split equally across linked buildings for building-level load allocation.",
            ],
        }

        calculations = {
            "engine_id": "ELE-001",
            "processing_timestamp": processing_timestamp,
            "diversity_factor": DEFAULT_DIVERSITY_FACTOR,
            "transformer_power_factor": TRANSFORMER_POWER_FACTOR,
            "dg_power_factor": DG_POWER_FACTOR,
            "equipment_records": equipment_rows,
            "building_summary": building_summary_rows,
            "department_summary": department_summary_rows,
            "plant_summary": plant_summary,
        }

        return calculations, validation

    def _build_summary(
        self,
        equipment_master: dict[str, Any],
        site_master: dict[str, Any],
        building_name_map: dict[str, str],
        calculations: dict[str, Any],
        validation: dict[str, Any],
        processing_timestamp: str,
    ) -> dict[str, Any]:
        plant = calculations["plant_summary"]
        dashboard_cards = [
            {"label": "Equipment", "value": plant["total_equipment"]},
            {"label": "Connected Load (kW)", "value": _fmt(plant["connected_load_kw"])},
            {"label": "Demand Load (kW)", "value": _fmt(plant["demand_load_kw"])},
            {"label": "Recommended Transformer (kVA)", "value": _fmt(plant["recommended_transformer_rating_kva"])},
            {"label": "Recommended DG (kVA)", "value": _fmt(plant["recommended_dg_rating_kva"])},
        ]

        return {
            "engine_id": "ELE-001",
            "title": "Electrical Load Engine Summary",
            "revision": "Rev-00",
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "processing_timestamp": processing_timestamp,
            "diversity_factor": DEFAULT_DIVERSITY_FACTOR,
            "transformer_power_factor": TRANSFORMER_POWER_FACTOR,
            "dg_power_factor": DG_POWER_FACTOR,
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
                "cards": dashboard_cards,
                "largest_consumer_building": {
                    "building_id": plant["largest_consumer_building_id"],
                    "building_name": plant["largest_consumer_building_name"],
                    "connected_load_kw": plant["largest_consumer_connected_load_kw"],
                    "demand_load_kw": plant["largest_consumer_demand_load_kw"],
                },
                "chart_data": {
                    "building_loads": [
                        {
                            "building_id": item["building_id"],
                            "building_name": item["building_name"],
                            "connected_load_kw": item["connected_load_kw"],
                            "demand_load_kw": item["demand_load_kw"],
                        }
                        for item in calculations["building_summary"]
                    ],
                    "department_loads": [
                        {
                            "department_name": item["department_name"],
                            "connected_load_kw": item["connected_load_kw"],
                            "demand_load_kw": item["demand_load_kw"],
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

    def _write_reports(
        self,
        summary: dict[str, Any],
        calculations: dict[str, Any],
        validation: dict[str, Any],
        processing_timestamp: str,
    ) -> None:
        plant = summary["plant_summary"]
        building_summary = summary["building_summary"]
        department_summary = summary["department_summary"]

        load_report = [
            "# Electrical Load Report",
            "",
            "- Engine ID: `ELE-001`",
            f"- Processing Timestamp: `{processing_timestamp}`",
            f"- Architecture Version: `{ARCHITECTURE_VERSION}`",
            f"- Architecture Status: `{ARCHITECTURE_STATUS}`",
            f"- Diversity Factor: `{DEFAULT_DIVERSITY_FACTOR}`",
            f"- Equipment Processed: `{plant['total_equipment']}`",
            f"- Equipment with Missing Power: `{plant['equipment_with_missing_power']}`",
            f"- Shared Equipment Records: `{plant['shared_equipment']}`",
            "",
            "## Plant Summary",
            "",
            f"- Connected Load: `{_fmt(plant['connected_load_kw'])} kW`",
            f"- Demand Load: `{_fmt(plant['demand_load_kw'])} kW`",
            f"- Required Transformer: `{_fmt(plant['required_transformer_kva'])} kVA`",
            f"- Recommended Transformer: `{_fmt(plant['recommended_transformer_rating_kva'])} kVA`",
            f"- Required DG: `{_fmt(plant['required_dg_kva'])} kVA`",
            f"- Recommended DG: `{_fmt(plant['recommended_dg_rating_kva'])} kVA`",
            f"- Largest Consumer Building: `{plant['largest_consumer_building_name']}`",
            "",
            "## Calculation Notes",
            "",
            "- Connected load is `Quantity x Power Requirement`.",
            "- Demand load is `Connected Load x Diversity Factor`.",
            "- Shared equipment is allocated equally across linked buildings for building-level summaries.",
            "- Unknown power values remain `NULL` and are excluded from connected-load math.",
        ]
        self.write_markdown(self.paths.deliverables_dir / "Electrical_Load_Report.md", "\n".join(load_report) + "\n")

        building_rows = []
        for item in building_summary:
            building_rows.append(
                [
                    item["building_name"],
                    item["equipment_count"],
                    _fmt(item["connected_load_kw"]),
                    _fmt(item["demand_load_kw"]),
                    item["transformer_allocation"],
                    item["remarks"],
                ]
            )
        building_report = [
            "# Building Load Summary",
            "",
            _markdown_table(
                ["Building Name", "Equipment Count", "Connected Load (kW)", "Demand Load (kW)", "Transformer Allocation", "Remarks"],
                building_rows,
            ),
            "",
            "## Building Totals",
            "",
        ]
        self.write_markdown(self.paths.deliverables_dir / "Building_Load_Summary.md", "\n".join(building_report) + "\n")

        transformer_report = [
            "# Transformer Recommendation",
            "",
            _markdown_table(
                ["Metric", "Value"],
                [
                    ["Demand Load (kW)", _fmt(plant["demand_load_kw"])],
                    ["Power Factor Used", _fmt(TRANSFORMER_POWER_FACTOR, 2)],
                    ["Required kVA", _fmt(plant["required_transformer_kva"])],
                    ["Recommended Standard Rating (kVA)", _fmt(plant["recommended_transformer_rating_kva"])],
                ],
            ),
            "",
            "## Standard Rating Rule",
            "",
            "- Select the smallest standard rating that is greater than or equal to the required kVA.",
            "- The transformer recommendation uses a conservative power factor of 0.90.",
        ]
        self.write_markdown(self.paths.deliverables_dir / "Transformer_Recommendation.md", "\n".join(transformer_report) + "\n")

        dg_report = [
            "# DG Recommendation",
            "",
            _markdown_table(
                ["Metric", "Value"],
                [
                    ["Demand Load (kW)", _fmt(plant["demand_load_kw"])],
                    ["Power Factor Used", _fmt(DG_POWER_FACTOR, 2)],
                    ["Required kVA", _fmt(plant["required_dg_kva"])],
                    ["Recommended Standard Size (kVA)", _fmt(plant["recommended_dg_rating_kva"])],
                ],
            ),
            "",
            "## Standard Rating Rule",
            "",
            "- Select the smallest standard DG size that is greater than or equal to the required kVA.",
            "- The DG recommendation uses a conservative power factor of 0.80.",
        ]
        self.write_markdown(self.paths.deliverables_dir / "DG_Recommendation.md", "\n".join(dg_report) + "\n")

        plant_table_rows = [
            ["Total Equipment", plant["total_equipment"]],
            ["Powered Equipment", plant["powered_equipment"]],
            ["Equipment with Missing Power", plant["equipment_with_missing_power"]],
            ["Shared Equipment", plant["shared_equipment"]],
            ["Connected Load (kW)", _fmt(plant["connected_load_kw"])],
            ["Demand Load (kW)", _fmt(plant["demand_load_kw"])],
            ["Required Transformer (kVA)", _fmt(plant["required_transformer_kva"])],
            ["Recommended Transformer (kVA)", _fmt(plant["recommended_transformer_rating_kva"])],
            ["Required DG (kVA)", _fmt(plant["required_dg_kva"])],
            ["Recommended DG (kVA)", _fmt(plant["recommended_dg_rating_kva"])],
            ["Largest Consumer Building", plant["largest_consumer_building_name"]],
        ]
        calc_report = [
            "# Electrical Calculation Report",
            "",
            f"- Engine ID: `ELE-001`",
            f"- Processing Timestamp: `{processing_timestamp}`",
            f"- Architecture Version: `{ARCHITECTURE_VERSION}`",
            f"- Architecture Status: `{ARCHITECTURE_STATUS}`",
            "",
            "## Plant Calculation Summary",
            "",
            _markdown_table(["Metric", "Value"], plant_table_rows),
            "",
            "## Department Summary",
            "",
            _markdown_table(
                ["Department", "Equipment Count", "Connected Load (kW)", "Demand Load (kW)"],
                [
                    [item["department_name"], item["equipment_count"], _fmt(item["connected_load_kw"]), _fmt(item["demand_load_kw"])]
                    for item in department_summary
                ],
            ),
            "",
            "## Calculation Method",
            "",
            "- Connected load is calculated from frozen MER-001 equipment quantities and power requirements.",
            f"- Demand load applies the configurable diversity factor of {DEFAULT_DIVERSITY_FACTOR}.",
            "- Transformer and DG recommendations are selected from standard engineering ratings.",
            "- Missing power values remain NULL and are reported in the validation output.",
        ]
        self.write_markdown(self.paths.deliverables_dir / "Electrical_Calculation_Report.md", "\n".join(calc_report) + "\n")

        validation_report = [
            "# Electrical Validation Report",
            "",
            _markdown_table(
                ["Check", "Result", "Details"],
                [
                    ["Equipment Count", "PASS" if validation["equipment_count_processed"] == validation["equipment_count_expected"] else "FAIL", f"{validation['equipment_count_processed']} processed"],
                    ["Equipment with Missing Power", "PASS", f"{validation['equipment_with_missing_power']} records retained as NULL"],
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
        self.write_markdown(self.paths.deliverables_dir / "Electrical_Validation_Report.md", "\n".join(validation_report) + "\n")


def main() -> LoadResult:
    engine = ElectricalLoadEngine()
    return engine.run()


if __name__ == "__main__":
    main()
