"""
WTR-001 Water Demand Analytics Engine.

Calculation and reporting only.
Reads the frozen Package-2 engineering baselines and generates reusable
water analytics outputs without modifying the source repositories.
"""

from __future__ import annotations

import json
import re
import sys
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
from core.engineering_constants import LITERS_PER_DAY_PER_LPH, LITERS_PER_DAY_PER_LPM, LITERS_PER_KL, LPM_FROM_LPD
from core.engineering_constants import WATER_DIVERSITY_FACTOR
from core.validation import build_building_lookup, build_building_name_map, detect_duplicate_ids, is_missing, normalize_number


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat()


def _fmt(value: float | int | None, digits: int = 2) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, int):
        return f"{value}"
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


def _parse_water_requirement(raw: Any) -> tuple[float | None, str | None, float | None, str | None]:
    if is_missing(raw):
        return None, None, None, None

    text = str(raw).strip().replace(",", "")
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*(KLD|KL\s*storage|LPH|LPM)\b", text, re.IGNORECASE)
    if not match:
        return None, None, None, None

    amount = float(match.group(1))
    unit = re.sub(r"\s+", " ", match.group(2).upper()).strip()

    if unit == "KLD":
        normalized = amount * LITERS_PER_KL
        kind = "demand"
    elif unit == "KL STORAGE":
        normalized = amount * LITERS_PER_KL
        kind = "storage"
    elif unit == "LPH":
        normalized = amount * LITERS_PER_DAY_PER_LPH
        kind = "flow"
    elif unit == "LPM":
        normalized = amount * LITERS_PER_DAY_PER_LPM
        kind = "flow"
    else:
        return None, None, None, None

    return amount, unit, normalized, kind


def _resolve_buildings(
    record: dict[str, Any],
    building_name_map: dict[str, str],
    building_lookup: dict[str, dict[str, Any]],
) -> tuple[list[str], list[str]]:
    linked_ids = [str(item).strip() for item in (record.get("linked_building_ids") or []) if str(item).strip()]
    linked_names = [str(item).strip() for item in (record.get("linked_building_names") or []) if str(item).strip()]

    if linked_ids:
        if not linked_names:
            linked_names = [building_name_map.get(building_id, building_id) for building_id in linked_ids]
        return linked_ids, linked_names

    area_building = str(record.get("area_building") or "").strip()
    if area_building:
        for building_id, building_name in building_name_map.items():
            if building_name.strip().lower() == area_building.lower():
                return [building_id], [building_name]
        for building_id, building in building_lookup.items():
            candidate = (
                building.get("object_name")
                or building.get("name")
                or building.get("label")
                or building.get("remarks")
                or ""
            )
            if str(candidate).strip().lower() == area_building.lower():
                return [building_id], [str(candidate).strip()]

    return [], []


@dataclass(frozen=True)
class LoadResult:
    engine_id: str
    processing_timestamp: str
    diversity_factor: float
    source_paths: dict[str, str]
    validation: dict[str, Any]
    calculations: dict[str, Any]
    summary: dict[str, Any]


class WaterLoadEngine(EngineeringAnalyticsBase):
    def __init__(self, package_root: Path | None = None):
        super().__init__(package_root=package_root, engine_id="WTR-001", engine_name="Water Demand Analytics Engine")
        self.water_dir = self.paths.package_root / "05_ECR" / "water"

    def run(self) -> LoadResult:
        import time
        start_time = time.time()
        self.logger.info("Initializing Water Demand Analytics Engine (WTR-001)...")
        self.logger.info(f"Architecture Version: {self.architecture_version}, Status: {self.architecture_status}")
        
        processing_timestamp = _now()
        self.logger.info("Loading engineering baseline data sources...")
        sources = self.load_sources()
        site_master = sources["site_master"]
        equipment_master = sources["equipment_master"]
        factory_model = sources["factory_model"]
        equipment_records = sources["equipment_records"]
        building_name_map = build_building_name_map(factory_model, equipment_records)
        building_lookup = build_building_lookup(site_master)
        self.logger.info(f"Loaded {len(equipment_records)} equipment records successfully.")

        self.logger.info("Executing water load calculations...")
        calculations, validation = self._calculate(
            equipment_records=equipment_records,
            building_name_map=building_name_map,
            building_lookup=building_lookup,
            processing_timestamp=processing_timestamp,
        )

        val_status = validation.get("validation_status", "PASS")
        if val_status == "FAIL":
            self.logger.error("Validation failed for water demand engine!")
        else:
            self.logger.info(f"Validation status: {val_status}")

        if validation.get("duplicate_equipment_ids", 0) > 0:
            self.logger.warning(f"Found {validation['duplicate_equipment_ids']} duplicate equipment IDs!")
        if validation.get("water_equipment_invalid_units", 0) > 0:
            self.logger.warning(f"Found {validation['water_equipment_invalid_units']} records with invalid water units!")

        summary = self._build_summary(
            site_master=site_master,
            equipment_master=equipment_master,
            building_name_map=building_name_map,
            calculations=calculations,
            validation=validation,
            processing_timestamp=processing_timestamp,
        )

        payload = {
            "engine_id": "WTR-001",
            "title": "Water Demand Analytics Engine",
            "revision": "Rev-00",
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "processing_timestamp": processing_timestamp,
            "diversity_factor": WATER_DIVERSITY_FACTOR,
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
        self.write_json(self.water_dir / "water_calculations.json", payload)
        self.write_json(self.water_dir / "water_summary.json", summary)

        self.logger.info("Writing preliminary engineering reports...")
        self._write_reports(summary, calculations, validation, processing_timestamp)

        self.logger.info("Generating and standardizing EDQI report...")
        building_records = [
            item
            for item in factory_model.get("objects", [])
            if str(item.get("object_id", "")).startswith("BLD-")
        ]
        edqi_summary = build_edqi_summary(equipment_records, engine_id="EDF-001", source_register="MER-001", building_records=building_records)
        write_edqi_outputs(edqi_summary, self.paths.package_root / "05_ECR")

        self.logger.info("Running standardization pass...")
        from standardize_analytics_outputs import standardize_engine
        standardize_engine("WTR-001")
        self.logger.info("Standardization pass complete.")

        plant = summary["plant_summary"]
        self.logger.summary("Water Analytics Summary:")
        self.logger.summary(f"  Total Equipment: {plant['total_equipment']}")
        self.logger.summary(f"  Connected Water: {plant['connected_water_demand_lpd']} L/day")
        self.logger.summary(f"  Peak Water: {plant['peak_water_demand_lpd']} L/day")
        self.logger.summary(f"  Recommended Underground Tank: {plant['recommended_underground_water_tank_lpd']} L")
        self.logger.summary(f"  Recommended Overhead Tank: {plant['recommended_overhead_water_tank_lpd']} L")

        self.logger.info("Running Factory Intelligence smoke test...")
        self.run_factory_intelligence_smoke_test()

        elapsed = time.time() - start_time
        self.logger.execution_time(elapsed)

        return LoadResult(
            engine_id="WTR-001",
            processing_timestamp=processing_timestamp,
            diversity_factor=WATER_DIVERSITY_FACTOR,
            source_paths=payload["source_repositories"],
            validation=validation,
            calculations=calculations,
            summary=summary,
        )

    def _calculate(
        self,
        *,
        equipment_records: list[dict[str, Any]],
        building_name_map: dict[str, str],
        building_lookup: dict[str, dict[str, Any]],
        processing_timestamp: str,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        equipment_rows: list[dict[str, Any]] = []
        building_totals: dict[str, dict[str, Any]] = defaultdict(lambda: {
            "equipment_count": 0,
            "connected_water_lpd": 0.0,
            "peak_water_lpd": 0.0,
        })
        department_totals: dict[str, dict[str, Any]] = defaultdict(lambda: {
            "equipment_count": 0,
            "connected_water_lpd": 0.0,
            "peak_water_lpd": 0.0,
        })

        seen_ids: set[str] = set()
        duplicate_ids = 0
        negative_values = 0
        zero_values = 0
        missing_water_requirement = 0
        invalid_units = 0
        missing_building_mapping = 0
        missing_department_mapping = 0
        calculation_errors = 0
        water_equipment_processed = 0
        water_equipment_null = 0
        textual_requirement_count = 0
        shared_equipment = 0
        connected_water_total = 0.0
        plant_total_equipment = len(equipment_records)

        for record in equipment_records:
            equipment_id = str(record.get("equipment_id") or "").strip()
            equipment_name = str(record.get("equipment_name") or "").strip()
            category = str(record.get("category") or "").strip() or "Unknown"
            quantity = normalize_number(record.get("quantity"))
            water_raw = record.get("water_requirement")
            water_amount, water_unit, water_normalized_lpd, water_kind = _parse_water_requirement(water_raw)
            linked_building_ids, linked_building_names = _resolve_buildings(record, building_name_map, building_lookup)
            area_building = str(record.get("area_building") or "").strip() or None

            if equipment_id in seen_ids:
                duplicate_ids += 1
            seen_ids.add(equipment_id)

            if quantity is not None and quantity < 0:
                negative_values += 1
            if water_normalized_lpd is not None and water_normalized_lpd < 0:
                negative_values += 1
            if quantity == 0 or water_normalized_lpd == 0:
                zero_values += 1

            if not linked_building_ids:
                missing_building_mapping += 1
            if not category or category == "Unknown":
                missing_department_mapping += 1

            if is_missing(water_raw):
                missing_water_requirement += 1
                water_equipment_null += 1
                connected_water = None
                peak_water = None
                record_status = "NULL_WATER_RETAINED"
            elif water_normalized_lpd is None:
                invalid_units += 1
                water_equipment_null += 1
                connected_water = None
                peak_water = None
                record_status = "INVALID_WATER_UNIT_RETAINED"
            else:
                connected_water = (quantity or 0.0) * water_normalized_lpd
                peak_water = connected_water * WATER_DIVERSITY_FACTOR
                connected_water_total += connected_water
                water_equipment_processed += 1
                record_status = "CALCULATED"

            if connected_water is not None and linked_building_ids:
                if len(linked_building_ids) > 1:
                    shared_equipment += 1
                share_connected = connected_water / len(linked_building_ids)
                share_peak = peak_water / len(linked_building_ids)
                for building_id in linked_building_ids:
                    building_totals[building_id]["connected_water_lpd"] += share_connected
                    building_totals[building_id]["peak_water_lpd"] += share_peak
            elif connected_water is not None and not linked_building_ids:
                calculation_errors += 1

            if linked_building_ids:
                for building_id in linked_building_ids:
                    building_totals[building_id]["equipment_count"] += 1

            department_totals[category]["equipment_count"] += 1
            if connected_water is not None:
                department_totals[category]["connected_water_lpd"] += connected_water
                department_totals[category]["peak_water_lpd"] += peak_water or 0.0

            equipment_rows.append(
                {
                    "equipment_id": equipment_id,
                    "equipment_name": equipment_name,
                    "category": category,
                    "quantity": quantity,
                    "area_building": area_building,
                    "water_requirement_raw": water_raw,
                    "water_requirement_unit": water_unit,
                    "water_requirement_type": water_kind,
                    "water_requirement_lpd_per_unit": round(water_normalized_lpd, 2) if water_normalized_lpd is not None else None,
                    "connected_water_demand_lpd": round(connected_water, 2) if connected_water is not None else None,
                    "peak_water_demand_lpd": round(peak_water, 2) if peak_water is not None else None,
                    "demand_factor": WATER_DIVERSITY_FACTOR if connected_water is not None else None,
                    "linked_building_ids": linked_building_ids,
                    "linked_building_names": linked_building_names,
                    "building_allocations": [
                        {
                            "building_id": building_id,
                            "building_name": building_name_map.get(building_id, building_id),
                            "allocated_connected_water_lpd": round(connected_water / len(linked_building_ids), 2) if connected_water is not None else None,
                            "allocated_peak_water_lpd": round((peak_water or 0.0) / len(linked_building_ids), 2) if connected_water is not None else None,
                        }
                        for building_id in linked_building_ids
                    ],
                    "source_register_id": record.get("source_register_id"),
                    "source_row": record.get("source_row"),
                    "source_sheet": record.get("source_sheet"),
                    "calculation_status": record_status,
                }
            )

        building_summary: list[dict[str, Any]] = []
        for building_id, totals in sorted(building_totals.items()):
            building_summary.append(
                {
                    "building_id": building_id,
                    "building_name": building_name_map.get(building_id, building_id),
                    "equipment_count": totals["equipment_count"],
                    "connected_water_demand_lpd": round(totals["connected_water_lpd"], 2),
                    "peak_water_demand_lpd": round(totals["peak_water_lpd"], 2),
                    "water_allocation": "Future",
                    "remarks": "Shared water equipment is allocated equally across linked buildings.",
                }
            )

        department_summary: list[dict[str, Any]] = []
        for department, totals in sorted(department_totals.items(), key=lambda item: (-item[1]["connected_water_lpd"], item[0])):
            department_summary.append(
                {
                    "department_name": department,
                    "equipment_count": totals["equipment_count"],
                    "connected_water_demand_lpd": round(totals["connected_water_lpd"], 2),
                    "peak_water_demand_lpd": round(totals["peak_water_lpd"], 2),
                }
            )

        one_day_storage_lpd = round(connected_water_total, 2)
        recommended_transfer_pump_flow_lpm = round((connected_water_total * WATER_DIVERSITY_FACTOR) * LPM_FROM_LPD, 2)
        recommended_pressure_pump_flow_lpm = recommended_transfer_pump_flow_lpm

        plant_summary = {
            "total_equipment": plant_total_equipment,
            "water_equipment_processed": water_equipment_processed,
            "water_equipment_with_missing_requirement": missing_water_requirement,
            "water_equipment_with_null_or_invalid_requirement": water_equipment_null,
            "water_equipment_with_textual_requirement": textual_requirement_count,
            "shared_equipment": shared_equipment,
            "connected_water_demand_lpd": round(connected_water_total, 2),
            "peak_water_demand_lpd": round(connected_water_total * WATER_DIVERSITY_FACTOR, 2),
            "one_day_storage_lpd": one_day_storage_lpd,
            "recommended_underground_water_tank_lpd": one_day_storage_lpd,
            "recommended_overhead_water_tank_lpd": None,
            "recommended_transfer_pump_flow_lpm": recommended_transfer_pump_flow_lpm,
            "recommended_pressure_pump_flow_lpm": recommended_pressure_pump_flow_lpm,
            "recommended_transfer_pump_motor_rating_kw": None,
            "recommended_pressure_pump_motor_rating_kw": None,
            "largest_consumer_building_id": None,
            "largest_consumer_building_name": None,
            "largest_consumer_connected_water_lpd": None,
            "largest_consumer_peak_water_lpd": None,
        }

        if building_summary:
            largest = max(building_summary, key=lambda item: float(item["connected_water_demand_lpd"] or 0.0))
            plant_summary["largest_consumer_building_id"] = largest["building_id"]
            plant_summary["largest_consumer_building_name"] = largest["building_name"]
            plant_summary["largest_consumer_connected_water_lpd"] = largest["connected_water_demand_lpd"]
            plant_summary["largest_consumer_peak_water_lpd"] = largest["peak_water_demand_lpd"]

        validation = {
            "equipment_count_expected": plant_total_equipment,
            "equipment_count_processed": len(equipment_rows),
            "water_equipment_processed": water_equipment_processed,
            "water_equipment_missing_requirement": missing_water_requirement,
            "water_equipment_invalid_units": invalid_units,
            "duplicate_equipment_ids": duplicate_ids,
            "missing_building_mapping": missing_building_mapping,
            "missing_department_mapping": missing_department_mapping,
            "negative_values": negative_values,
            "zero_values": zero_values,
            "calculation_errors": calculation_errors,
            "validation_status": "PASS"
            if duplicate_ids == 0 and invalid_units == 0 and negative_values == 0 and calculation_errors == 0
            else "FAIL",
            "notes": [
                "Connected water demand is calculated from quantity multiplied by the normalized source water requirement.",
                "KLD and KL storage entries are normalized to liters per day for aggregation and reporting.",
                "LPH and LPM entries are normalized to liters per day using fixed engineering conversions.",
                "Unknown or missing water values remain NULL and are not estimated.",
                "Shared water equipment is split equally across linked buildings for building-level summaries.",
            ],
        }

        calculations = {
            "engine_id": "WTR-001",
            "processing_timestamp": processing_timestamp,
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "diversity_factor": WATER_DIVERSITY_FACTOR,
            "equipment_records": equipment_rows,
            "building_summary": building_summary,
            "department_summary": department_summary,
            "plant_summary": plant_summary,
        }

        return calculations, validation

    def _build_summary(
        self,
        *,
        site_master: dict[str, Any],
        equipment_master: dict[str, Any],
        building_name_map: dict[str, str],
        calculations: dict[str, Any],
        validation: dict[str, Any],
        processing_timestamp: str,
    ) -> dict[str, Any]:
        plant = calculations["plant_summary"]
        return {
            "engine_id": "WTR-001",
            "title": "Water Demand Analytics Engine Summary",
            "revision": "Rev-00",
            "architecture_version": ARCHITECTURE_VERSION,
            "architecture_status": ARCHITECTURE_STATUS,
            "processing_timestamp": processing_timestamp,
            "diversity_factor": WATER_DIVERSITY_FACTOR,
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
                    {"label": "Connected Water (L/day)", "value": _fmt(plant["connected_water_demand_lpd"])},
                    {"label": "Peak Water (L/day)", "value": _fmt(plant["peak_water_demand_lpd"])},
                    {"label": "One Day Storage (L)", "value": _fmt(plant["one_day_storage_lpd"])},
                    {"label": "Transfer Pump Flow (LPM)", "value": _fmt(plant["recommended_transfer_pump_flow_lpm"])},
                ],
                "largest_consumer_building": {
                    "building_id": plant["largest_consumer_building_id"],
                    "building_name": plant["largest_consumer_building_name"],
                    "connected_water_demand_lpd": plant["largest_consumer_connected_water_lpd"],
                    "peak_water_demand_lpd": plant["largest_consumer_peak_water_lpd"],
                },
                "chart_data": {
                    "building_loads": [
                        {
                            "building_id": item["building_id"],
                            "building_name": item["building_name"],
                            "connected_water_demand_lpd": item["connected_water_demand_lpd"],
                            "peak_water_demand_lpd": item["peak_water_demand_lpd"],
                        }
                        for item in calculations["building_summary"]
                    ],
                    "department_loads": [
                        {
                            "department_name": item["department_name"],
                            "connected_water_demand_lpd": item["connected_water_demand_lpd"],
                            "peak_water_demand_lpd": item["peak_water_demand_lpd"],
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
        building_rows = [
            [
                item["building_name"],
                item["equipment_count"],
                _fmt(item["connected_water_demand_lpd"]),
                _fmt(item["peak_water_demand_lpd"]),
                item["water_allocation"],
                item["remarks"],
            ]
            for item in summary["building_summary"]
        ]

        load_report = [
            "# Water Load Report",
            "",
            "- Engine ID: `WTR-001`",
            f"- Processing Timestamp: `{processing_timestamp}`",
            f"- Architecture Version: `{ARCHITECTURE_VERSION}`",
            f"- Architecture Status: `{ARCHITECTURE_STATUS}`",
            f"- Diversity Factor: `{WATER_DIVERSITY_FACTOR}`",
            f"- Equipment Processed: `{plant['total_equipment']}`",
            f"- Water Records with Numeric Requirement: `{plant['water_equipment_processed']}`",
            f"- Records with Missing Requirement: `{plant['water_equipment_with_missing_requirement']}`",
            "",
            "## Plant Summary",
            "",
            f"- Connected Water Demand: `{_fmt(plant['connected_water_demand_lpd'])} L/day`",
            f"- Peak Water Demand: `{_fmt(plant['peak_water_demand_lpd'])} L/day`",
            f"- One Day Storage: `{_fmt(plant['one_day_storage_lpd'])} L`",
            f"- Recommended Underground Tank: `{_fmt(plant['recommended_underground_water_tank_lpd'])} L`",
            f"- Recommended Overhead Tank: `{_fmt(plant['recommended_overhead_water_tank_lpd'])}`",
            f"- Recommended Transfer Pump Flow: `{_fmt(plant['recommended_transfer_pump_flow_lpm'])} LPM`",
            f"- Recommended Pressure Pump Flow: `{_fmt(plant['recommended_pressure_pump_flow_lpm'])} LPM`",
            f"- Largest Consumer Building: `{plant['largest_consumer_building_name']}`",
            "",
            "## Calculation Notes",
            "",
            "- Connected water demand is `Quantity x Normalized Water Requirement`.",
            "- KLD and KL storage values are normalized to liters per day for common aggregation.",
            "- LPH values are converted to liters per day using a 24-hour basis.",
            "- LPM values are converted to liters per day using a 1,440-minute basis.",
            "- Storage sizing is documented as a one-day storage recommendation based on connected water demand.",
            "- Overhead tank and pump motor ratings remain `NULL` where the source data does not support a defensible calculation.",
        ]
        self.write_markdown(self.paths.deliverables_dir / "Water_Load_Report.md", "\n".join(load_report) + "\n")

        building_report = [
            "# Building Water Summary",
            "",
            _markdown_table(
                ["Building Name", "Equipment Count", "Connected Water (L/day)", "Peak Water (L/day)", "Water Allocation", "Remarks"],
                building_rows,
            ),
        ]
        self.write_markdown(self.paths.deliverables_dir / "Building_Water_Summary.md", "\n".join(building_report) + "\n")

        storage_report = [
            "# Water Storage Recommendation",
            "",
            _markdown_table(
                ["Metric", "Value"],
                [
                    ["Connected Water Demand (L/day)", _fmt(plant["connected_water_demand_lpd"])],
                    ["Peak Water Demand (L/day)", _fmt(plant["peak_water_demand_lpd"])],
                    ["One Day Storage (L)", _fmt(plant["one_day_storage_lpd"])],
                    ["Underground Water Tank (L)", _fmt(plant["recommended_underground_water_tank_lpd"])],
                    ["Overhead Water Tank (L)", _fmt(plant["recommended_overhead_water_tank_lpd"])],
                ],
            ),
            "",
            "## Assumptions",
            "",
            "- One-day storage is anchored to the connected-water total because storage must cover the full daily requirement.",
            "- No overhead-tank sizing factor is inferred from the frozen data set, so that recommendation remains `NULL`.",
        ]
        self.write_markdown(self.paths.deliverables_dir / "Water_Storage_Recommendation.md", "\n".join(storage_report) + "\n")

        pump_report = [
            "# Pump Recommendation",
            "",
            _markdown_table(
                ["Metric", "Value"],
                [
                    ["Transfer Pump Flow (LPM)", _fmt(plant["recommended_transfer_pump_flow_lpm"])],
                    ["Transfer Pump Motor Rating (kW)", _fmt(plant["recommended_transfer_pump_motor_rating_kw"])],
                    ["Pressure Pump Flow (LPM)", _fmt(plant["recommended_pressure_pump_flow_lpm"])],
                    ["Pressure Pump Motor Rating (kW)", _fmt(plant["recommended_pressure_pump_motor_rating_kw"])],
                ],
            ),
            "",
            "## Assumptions",
            "",
            "- Pump flow is reported as a peak-demand equivalent converted to LPM.",
            "- Motor rating cannot be calculated from the frozen PMDB because head, efficiency, and duty-cycle data are not provided.",
        ]
        self.write_markdown(self.paths.deliverables_dir / "Pump_Recommendation.md", "\n".join(pump_report) + "\n")

        calc_report = [
            "# Water Calculation Report",
            "",
            f"- Engine ID: `WTR-001`",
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
                    ["Water Records with Numeric Requirement", plant["water_equipment_processed"]],
                    ["Records with Missing Requirement", plant["water_equipment_with_missing_requirement"]],
                    ["Shared Equipment", plant["shared_equipment"]],
                    ["Connected Water Demand (L/day)", _fmt(plant["connected_water_demand_lpd"])],
                    ["Peak Water Demand (L/day)", _fmt(plant["peak_water_demand_lpd"])],
                    ["One Day Storage (L)", _fmt(plant["one_day_storage_lpd"])],
                    ["Underground Tank (L)", _fmt(plant["recommended_underground_water_tank_lpd"])],
                    ["Overhead Tank (L)", _fmt(plant["recommended_overhead_water_tank_lpd"])],
                    ["Transfer Pump Flow (LPM)", _fmt(plant["recommended_transfer_pump_flow_lpm"])],
                    ["Pressure Pump Flow (LPM)", _fmt(plant["recommended_pressure_pump_flow_lpm"])],
                    ["Largest Consumer Building", plant["largest_consumer_building_name"]],
                ],
            ),
            "",
            "## Department Summary",
            "",
            _markdown_table(
                ["Department", "Equipment Count", "Connected Water (L/day)", "Peak Water (L/day)"],
                [
                    [
                        item["department_name"],
                        item["equipment_count"],
                        _fmt(item["connected_water_demand_lpd"]),
                        _fmt(item["peak_water_demand_lpd"]),
                    ]
                    for item in summary["department_summary"]
                ],
            ),
            "",
            "## Calculation Method",
            "",
            "- The engine reads only the frozen PMDB records.",
            "- Numeric source values are normalized to liters per day before aggregation.",
            "- Unknown or missing water values remain NULL and are not estimated.",
        ]
        self.write_markdown(self.paths.deliverables_dir / "Water_Calculation_Report.md", "\n".join(calc_report) + "\n")

        validation_report = [
            "# Water Validation Report",
            "",
            _markdown_table(
                ["Metric", "Value"],
                [
                    ["Equipment Count Expected", validation["equipment_count_expected"]],
                    ["Equipment Count Processed", validation["equipment_count_processed"]],
                    ["Water Records Processed", validation["water_equipment_processed"]],
                    ["Missing Water Requirement", validation["water_equipment_missing_requirement"]],
                    ["Invalid Water Units", validation["water_equipment_invalid_units"]],
                    ["Duplicate Equipment IDs", validation["duplicate_equipment_ids"]],
                    ["Missing Building Mapping", validation["missing_building_mapping"]],
                    ["Missing Department Mapping", validation["missing_department_mapping"]],
                    ["Negative Values", validation["negative_values"]],
                    ["Zero Values", validation["zero_values"]],
                    ["Calculation Errors", validation["calculation_errors"]],
                    ["Validation Status", validation["validation_status"]],
                ],
            ),
            "",
            "## Validation Notes",
            "",
            *[f"- {note}" for note in validation["notes"]],
        ]
        self.write_markdown(self.paths.deliverables_dir / "Water_Validation_Report.md", "\n".join(validation_report) + "\n")


def main() -> None:
    engine = WaterLoadEngine()
    result = engine.run()
    print(f"Completed {result.engine_id} at {result.processing_timestamp}")


if __name__ == "__main__":
    main()
