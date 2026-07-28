"""Engineering Data Quality Index generation."""

from __future__ import annotations

import json
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .engineering_constants import ARCHITECTURE_STATUS, ARCHITECTURE_VERSION
from .report_writer import markdown_table
from .validation import is_missing, is_text_value, normalize_number


def _timestamp() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat()


def _as_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


ATTRIBUTE_SPECS = OrderedDict(
    [
        ("Power Requirement", {"field": "power_requirement_kw", "type": "numeric"}),
        ("Air Requirement", {"field": "air_requirement", "type": "mixed"}),
        ("Water Requirement", {"field": "water_requirement", "type": "mixed"}),
        ("Footprint Area", {"field": "floor_space_sqft", "type": "numeric"}),
        ("Equipment Cost", {"field": "unit_cost_inr", "type": "numeric"}),
        ("Useful Life", {"field": "useful_life_years", "type": "numeric"}),
        ("Installation Year", {"field": "installation_year", "type": "numeric"}),
        ("Weight", {"field": "weight_kg", "type": "numeric"}),
        ("Dimensions", {"field": "dimensions", "type": "text"}),
    ]
)


def _attribute_quality(records: list[dict[str, Any]], label: str, field: str, attribute_type: str) -> dict[str, Any]:
    total_records = len(records)
    if attribute_type == "numeric":
        known = sum(1 for record in records if not is_missing(record.get(field)) and normalize_number(record.get(field)) is not None)
        invalid = sum(
            1
            for record in records
            if not is_missing(record.get(field))
            and (
                normalize_number(record.get(field)) is None
                or (normalize_number(record.get(field)) is not None and normalize_number(record.get(field)) <= 0)
            )
        )
        text_values = sum(1 for record in records if is_text_value(record.get(field)))
    elif attribute_type == "mixed":
        known = sum(1 for record in records if not is_missing(record.get(field)))
        invalid = sum(1 for record in records if is_text_value(record.get(field)) and not any(ch.isdigit() for ch in str(record.get(field))))
        text_values = sum(1 for record in records if is_text_value(record.get(field)))
    else:
        known = sum(1 for record in records if not is_missing(record.get(field)))
        invalid = sum(1 for record in records if is_text_value(record.get(field)) and not any(ch.isdigit() for ch in str(record.get(field))))
        text_values = sum(1 for record in records if is_text_value(record.get(field)))

    missing = total_records - known
    completeness = round((known / total_records) * 100.0, 1) if total_records else 0.0
    data_quality = round(max(0.0, completeness - ((invalid / total_records) * 100.0 if total_records else 0.0)), 1)
    return {
        "attribute": label,
        "field": field,
        "known_values": known,
        "missing_values": missing,
        "invalid_values": invalid,
        "text_values": text_values,
        "completeness_percent": completeness,
        "quality_index": data_quality,
    }


def build_edqi_summary(
    records: list[dict[str, Any]],
    *,
    engine_id: str = "EDF-001",
    source_register: str = "MER-001",
    building_records: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    attributes: list[dict[str, Any]] = []
    total_records = len(records)

    for label, spec in ATTRIBUTE_SPECS.items():
        attributes.append(_attribute_quality(records, label, spec["field"], spec["type"]))

    if building_records is not None:
        attributes.append(_attribute_quality(building_records, "Building Area", "area", "numeric"))

    overall_quality_index = round(sum(item["quality_index"] for item in attributes) / len(attributes), 1) if attributes else 0.0
    summary = {
        "engine_id": engine_id,
        "architecture_version": ARCHITECTURE_VERSION,
        "architecture_status": ARCHITECTURE_STATUS,
        "processing_timestamp": _timestamp(),
        "source_register": source_register,
        "total_records": total_records,
        "attributes": attributes,
        "overall_quality_index": overall_quality_index,
    }
    return summary


def write_edqi_outputs(summary: dict[str, Any], output_dir: str | Path) -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "edqi_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    rows = [
        [
            item["attribute"],
            item["known_values"],
            item["missing_values"],
            item["invalid_values"],
            item["text_values"],
            item["completeness_percent"],
            item["quality_index"],
        ]
        for item in summary.get("attributes", [])
    ]
    
    headers = ["Attribute", "Known Values", "Missing Values", "Invalid Values", "Text Values", "Completeness %", "Quality Index"]
    edqi_table = markdown_table(headers, rows)
    
    report = [
        "# EDQI Report",
        "",
        "## Purpose",
        "",
        "Engineering Data Quality Index for the frozen MER-001 equipment register.",
        "",
        "## Input Files",
        "",
        "- `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`",
        "",
        "## Calculation Method",
        "",
        "- Known, missing, invalid, and text values are counted from the frozen equipment register.",
        "- Completeness is calculated as `Known Values / Total Records x 100`.",
        "- Quality Index is calculated as completeness reduced by the invalid-value share.",
        "",
        "## Engineering Assumptions",
        "",
        "- No engineering values are estimated.",
        "- Missing attributes remain missing in the source register.",
        "",
        "## Results",
        "",
        f"- Engine ID: `{summary['engine_id']}`",
        f"- Architecture Version: `{summary['architecture_version']}`",
        f"- Architecture Status: `{summary['architecture_status']}`",
        f"- Processing Timestamp: `{summary['processing_timestamp']}`",
        f"- Source Register: `{summary['source_register']}`",
        f"- Total Records: `{summary['total_records']}`",
        f"- Overall EDQI: `{summary['overall_quality_index']}`",
        "",
        "## Building Summary",
        "",
        "- Not applicable to EDQI.",
        "",
        "## Plant Summary",
        "",
        "- Not applicable to EDQI.",
        "",
        "## Validation Summary",
        "",
        "- Not applicable to EDQI.",
        "",
        "## Engineering Data Quality",
        "",
        edqi_table,
        "",
        "## Remarks",
        "",
        "- This report reflects the frozen register state only.",
        "",
        "## Generated On",
        "",
        summary["processing_timestamp"],
        "",
        "## Engine Version",
        "",
        "Rev-00",
        "",
        "## Architecture Version",
        "",
        summary["architecture_version"],
    ]
    (output_dir / "EDQI_Report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
