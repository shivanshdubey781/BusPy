from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


def text_value(record: dict[str, Any], keys: list[str], fallback: str = "") -> str:
    for key in keys:
        value = record.get(key)
        if value is not None and value != "":
            return str(value)
    return fallback


def stable_guid(prefix: str, index: int) -> str:
    return f"{prefix}-{index:06d}"


def svg_id_for(code: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", code.strip())
    return cleaned or "UNMAPPED"


def extract_metadata_svg_ids(svg_path: Path) -> set[str]:
    if not svg_path.exists():
        return set()
    root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
    ids: set[str] = set()
    for element in root.iter():
        if element.attrib.get("data-type") and element.attrib.get("data-code") and element.attrib.get("data-name"):
            svg_id = element.attrib.get("id")
            if svg_id:
                ids.add(svg_id)
    return ids
