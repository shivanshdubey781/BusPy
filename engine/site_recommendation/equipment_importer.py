"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — Bulk Equipment Importer

Description:
Reads equipment master lists from XLSX or CSV files, parses columns,
resolves fire classes and footprints, performs quantity expansions,
and attaches a warnings list to the output tuple.

Version:
0.7.0-beta add-on v2
-------------------------------------------------------
"""

from __future__ import annotations

import csv
import math
import re
from pathlib import Path
from typing import Any

import openpyxl

from engine.site_recommendation.site_model import MachineSpec


class ImportedMachineTuple(tuple):
    """Custom tuple that supports an attached warnings list."""
    warnings: list[str] = []


def _parse_footprint(capacity: str | None, floor_space_sqft: float | None) -> tuple[tuple[float, float], list[str]]:
    """Parse machine footprint from capacity column regex or fallback to sqft."""
    warnings = []
    
    # 1. Try regex on Capacity
    if capacity:
        # Matches patterns like 3000x1500, 3000 x 1500, 3.5 x 2.0, with optional unit mm or m
        match = re.search(r"(\d+(?:\.\d+)?)\s*[xX]\s*(\d+(?:\.\d+)?)\s*(mm|m)?", str(capacity), re.IGNORECASE)
        if match:
            val1 = float(match.group(1))
            val2 = float(match.group(2))
            unit = match.group(3)
            
            # Determine if mm or m
            is_mm = False
            if unit:
                if unit.lower() == "mm":
                    is_mm = True
            else:
                # If no unit, assume mm if values are large
                if val1 >= 100 or val2 >= 100:
                    is_mm = True
            
            if is_mm:
                w = val1 / 1000.0
                h = val2 / 1000.0
            else:
                w = val1
                h = val2
                
            return (w, h), warnings

    # 2. Fallback to Sq.ft area
    if floor_space_sqft is not None and floor_space_sqft > 0:
        sqm = floor_space_sqft * 0.092903
        side = round(math.sqrt(sqm), 2)
        warnings.append(f"Footprint estimated as square {side}m x {side}m from area {floor_space_sqft} sq.ft")
        return (side, side), warnings
        
    warnings.append("Missing footprint data; defaulted to 2.0m x 2.0m")
    return (2.0, 2.0), warnings


def _parse_power(power_val: Any) -> float:
    """Safely convert power to float. Default to 0.0 if blank or NA."""
    if power_val is None:
        return 0.0
    val_str = str(power_val).strip().upper()
    if val_str in ("", "NA", "N/A", "NONE", "NULL"):
        return 0.0
    # Strip any non-numeric chars except decimals
    cleaned = "".join(c for c in val_str if c.isdigit() or c == ".")
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def _derive_fire_class(category: str | None, name: str | None) -> str | None:
    """Derive fire class based on Category and name keywords."""
    if not category:
        return None
        
    cat_upper = category.upper()
    name_upper = (name or "").upper()
    
    # Painting shop -> B
    if "PAINT" in cat_upper or "PAINTING" in cat_upper:
        return "B"
        
    # Gas system -> A
    if "GAS SYSTEM" in cat_upper:
        return "A"
        
    # Welding -> A if gas-related, else None
    if "WELDING" in cat_upper or "WELD" in cat_upper:
        gas_keywords = ["MIG", "TIG", "GAS", "CO2", "ARGON", "OXYGEN", "ACETYLENE", "MANIFOLD"]
        if any(kw in name_upper for kw in gas_keywords):
            return "A"
        return None
        
    return None


def _clean_string(val: Any) -> str:
    if val is None:
        return ""
    return str(val).strip()


# ---------------------------------------------------------------------------
# Importers
# ---------------------------------------------------------------------------

def import_from_xlsx(path: str | Path) -> tuple[MachineSpec, ...]:
    """Import machine specs from an Excel worksheet named 'Equipment Master'.

    Returns a custom ImportedMachineTuple containing the specs, with an
    attached .warnings list.
    """
    wb = openpyxl.load_workbook(path, data_only=True)
    if "Equipment Master" not in wb.sheetnames:
        raise ValueError("Worksheet 'Equipment Master' not found in XLSX file.")
        
    ws = wb["Equipment Master"]
    
    # Read headers
    header_row = None
    for r in range(1, 10):
        row_vals = [ws.cell(row=r, column=c).value for c in range(1, 20)]
        if "Equipment ID" in row_vals or "Equipment Name" in row_vals:
            header_row = r
            headers = [str(v).strip() if v is not None else "" for v in row_vals]
            break
            
    if header_row is None:
        raise ValueError("Could not find standard headers in Equipment Master sheet.")
        
    # Map column headers to indices (0-based)
    col_map = {h: i for i, h in enumerate(headers) if h}
    
    def col_val(row_cells, header_name):
        idx = col_map.get(header_name)
        if idx is not None and idx < len(row_cells):
            return row_cells[idx].value
        return None

    machines: list[MachineSpec] = []
    warnings: list[str] = []
    
    start_row = header_row + 1
    for r in range(start_row, ws.max_row + 1):
        row_cells = [ws.cell(row=r, column=c) for c in range(1, len(headers) + 1)]
        if not any(cell.value for cell in row_cells):
            continue  # empty row
            
        eq_id = _clean_string(col_val(row_cells, "Equipment ID"))
        eq_name = _clean_string(col_val(row_cells, "Equipment Name"))
        category = _clean_string(col_val(row_cells, "Category"))
        area = _clean_string(col_val(row_cells, "Area / Building"))
        
        if not eq_id:
            warnings.append(f"Row {r}: Missing Equipment ID. Skipped.")
            continue
            
        # Parse Quantity
        raw_qty = col_val(row_cells, "Quantity")
        try:
            qty = int(raw_qty) if raw_qty is not None else 1
        except (ValueError, TypeError):
            qty = 1
            warnings.append(f"Row {r} ({eq_id}): Invalid Quantity '{raw_qty}'; defaulted to 1")
            
        if qty <= 0:
            warnings.append(f"Row {r} ({eq_id}): Quantity is {qty}; skipped.")
            continue
            
        # Parse Power
        power_val = col_val(row_cells, "Power Requirement (kW)")
        power_kw = _parse_power(power_val)
        if power_val is None or str(power_val).strip() == "":
            warnings.append(f"Row {r} ({eq_id}): Power demand blank/NA; defaulted to 0.0 kW")
            
        # Parse Footprint
        raw_space = col_val(row_cells, "Floor Space (Sq.ft)")
        try:
            sqft = float(raw_space) if raw_space is not None else None
        except (ValueError, TypeError):
            sqft = None
            
        capacity = col_val(row_cells, "Capacity")
        footprint, fp_warns = _parse_footprint(capacity, sqft)
        for w in fp_warns:
            warnings.append(f"Row {r} ({eq_id}): {w}")
            
        # Derive Fire Class
        fire_class = _derive_fire_class(category, eq_name)
        
        # Quantity expansion
        for i in range(1, qty + 1):
            # If quantity is 1, keep code, otherwise suffix
            code = eq_id if qty == 1 else f"{eq_id}-{i}"
            machines.append(
                MachineSpec(
                    code=code,
                    footprint_m=footprint,
                    power_kw=power_kw,
                    phase=3,
                    label=eq_name,
                    assigned_area=area if area else None,
                    fire_class=fire_class,
                    category=category,   # store xlsx Category column directly
                )
            )

    result = ImportedMachineTuple(machines)
    result.warnings = warnings
    return result


def import_from_csv(path: str | Path) -> tuple[MachineSpec, ...]:
    """Import machine specs from a CSV file.

    Returns a custom ImportedMachineTuple containing the specs, with an
    attached .warnings list.
    """
    machines: list[MachineSpec] = []
    warnings: list[str] = []
    
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        
        # Standardize field names by striping whitespace
        fieldnames = [fn.strip() for fn in (reader.fieldnames or [])]
        reader.fieldnames = fieldnames
        
        for idx, row in enumerate(reader, start=2):
            eq_id = _clean_string(row.get("Equipment ID"))
            eq_name = _clean_string(row.get("Equipment Name"))
            category = _clean_string(row.get("Category"))
            area = _clean_string(row.get("Area / Building"))
            
            if not eq_id:
                warnings.append(f"Row {idx}: Missing Equipment ID. Skipped.")
                continue
                
            # Parse Quantity
            raw_qty = row.get("Quantity")
            try:
                qty = int(raw_qty) if raw_qty is not None else 1
            except (ValueError, TypeError):
                qty = 1
                warnings.append(f"Row {idx} ({eq_id}): Invalid Quantity '{raw_qty}'; defaulted to 1")
                
            if qty <= 0:
                warnings.append(f"Row {idx} ({eq_id}): Quantity is {qty}; skipped.")
                continue
                
            # Parse Power
            power_val = row.get("Power Requirement (kW)")
            power_kw = _parse_power(power_val)
            if power_val is None or str(power_val).strip() == "":
                warnings.append(f"Row {idx} ({eq_id}): Power demand blank/NA; defaulted to 0.0 kW")
                
            # Parse Footprint
            raw_space = row.get("Floor Space (Sq.ft)")
            try:
                sqft = float(raw_space) if raw_space is not None else None
            except (ValueError, TypeError):
                sqft = None
                
            capacity = row.get("Capacity")
            footprint, fp_warns = _parse_footprint(capacity, sqft)
            for w in fp_warns:
                warnings.append(f"Row {idx} ({eq_id}): {w}")
                
            # Derive Fire Class
            fire_class = _derive_fire_class(category, eq_name)
            
            # Quantity expansion
            for i in range(1, qty + 1):
                code = eq_id if qty == 1 else f"{eq_id}-{i}"
                machines.append(
                    MachineSpec(
                        code=code,
                        footprint_m=footprint,
                        power_kw=power_kw,
                        phase=3,
                        label=eq_name,
                        assigned_area=area if area else None,
                        fire_class=fire_class,
                    )
                )

    result = ImportedMachineTuple(machines)
    result.warnings = warnings
    return result
