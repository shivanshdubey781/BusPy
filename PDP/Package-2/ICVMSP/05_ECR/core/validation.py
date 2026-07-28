"""Reusable validation helpers for Engineering Analytics."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any, Iterable


def normalize_number(value: Any) -> float | None:
    if value in (None, "", "NA", "N/A", "na", "n/a"):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def is_missing(value: Any) -> bool:
    return value in (None, "", "NA", "N/A", "na", "n/a")


def is_text_value(value: Any) -> bool:
    if is_missing(value):
        return False
    if isinstance(value, str):
        try:
            float(value)
        except (TypeError, ValueError):
            return True
    return False


def count_missing_values(records: Iterable[dict[str, Any]], field: str) -> int:
    return sum(1 for record in records if is_missing(record.get(field)))


def count_text_values(records: Iterable[dict[str, Any]], field: str) -> int:
    return sum(1 for record in records if is_text_value(record.get(field)))


def count_negative_values(records: Iterable[dict[str, Any]], field: str) -> int:
    total = 0
    for record in records:
        value = normalize_number(record.get(field))
        if value is not None and value < 0:
            total += 1
    return total


def detect_duplicate_ids(records: Iterable[dict[str, Any]], key: str = "equipment_id") -> int:
    counts = Counter(str(record.get(key) or "").strip() for record in records)
    return sum(1 for value in counts.values() if value > 1)


def build_building_name_map(model: dict[str, Any], equipment_records: list[dict[str, Any]] | None = None) -> dict[str, str]:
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
                item.get("metadata", {}).get("label")
                or item.get("object_name")
                or item.get("object_type")
                or item["object_id"],
            )
    return mapping


def build_building_lookup(site_master: dict[str, Any]) -> dict[str, dict[str, Any]]:
    lookup: dict[str, dict[str, Any]] = {}
    for item in site_master.get("site_objects", []):
        if item.get("object_id", "").startswith("SITE-"):
            continue
        lookup[item["object_id"]] = item
    return lookup


def validate_equipment_records(
    records: list[dict[str, Any]],
    *,
    building_map: dict[str, Any] | None = None,
    id_key: str = "equipment_id",
    quantity_key: str = "quantity",
    numeric_fields: tuple[str, ...] = (),
    building_key: str = "linked_building_ids",
) -> dict[str, Any]:
    duplicate_ids = detect_duplicate_ids(records, id_key)
    missing_values = {field: count_missing_values(records, field) for field in numeric_fields}
    text_values = {field: count_text_values(records, field) for field in numeric_fields}
    negative_values = {field: count_negative_values(records, field) for field in numeric_fields}
    zero_values = {
        field: sum(1 for record in records if normalize_number(record.get(field)) == 0)
        for field in numeric_fields
    }
    missing_building_mapping = sum(1 for record in records if not record.get(building_key))
    invalid_units = sum(
        1
        for record in records
        for field in numeric_fields
        if isinstance(record.get(field), str) and any(token in str(record.get(field)) for token in ("INVALID", "??"))
    )
    parent_relationship = sum(
        1
        for record in records
        if record.get("parent_object") and building_map is not None and record.get("parent_object") not in building_map
    )
    return {
        "equipment_count": len(records),
        "duplicate_ids": duplicate_ids,
        "missing_values": missing_values,
        "text_values": text_values,
        "negative_values": negative_values,
        "zero_values": zero_values,
        "missing_building_mapping": missing_building_mapping,
        "invalid_units": invalid_units,
        "parent_relationship": parent_relationship,
    }
