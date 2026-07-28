"""
Generate the A1 Landscape factory layout SVG and metadata JSON
exactly matching the structural blueprint and flow logic shown in the user's drawing.
"""
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_SVG = ROOT / "output" / "ga001.svg"
OUTPUT_META = ROOT / "output" / "ga001.metadata.json"

PAGE_W = 841
PAGE_H = 594
MARGIN = 15

def svg_id(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", text.strip()).strip("_") or "X"

def esc(val) -> str:
    return xml_escape(str(val))

# Warm, high-fidelity color scheme matching the user's diagram
ZONE_STYLE = {
    # Row 1
    "PAINT_SHOP": {"fill": "#FEE2E2", "stroke": "#EF4444", "text_color": "#B91C1C", "label": "4. PAINT SHOP"},
    "BODY_ASSEMBLY": {"fill": "#DBEAFE", "stroke": "#3B82F6", "text_color": "#1D4ED8", "label": "3. BODY ASSEMBLY LINE"},
    "PREP_FAB": {"fill": "#DCFCE7", "stroke": "#22C55E", "text_color": "#15803D", "label": "2. PREPARATION & FABRICATION"},
    "RAW_MAT": {"fill": "#FCE7F3", "stroke": "#EC4899", "text_color": "#BE185D", "label": "1. RAW MATERIAL RECEIVING & STORAGE"},
    
    # Row 2
    "FINISHING": {"fill": "#FEF9C3", "stroke": "#EAB308", "text_color": "#A16207", "label": "5. FINISHING"},
    "QUALITY_TEST": {"fill": "#E0F2FE", "stroke": "#0EA5E9", "text_color": "#0369A1", "label": "6. QUALITY TESTING"},
    "INSPECTION": {"fill": "#F1F5F9", "stroke": "#64748B", "text_color": "#334155", "label": "7. INSPECTION"},
    "DISPATCH": {"fill": "#FEE2E2", "stroke": "#F43F5E", "text_color": "#BE123C", "label": "8. DISPATCH"},
    "MAINT_STORAGE": {"fill": "#F5F5F4", "stroke": "#78716C", "text_color": "#44403C", "label": "9. MAINTENANCE & STORAGE"},
    
    # Row 3
    "UTIL_AIR": {"fill": "#ECFEFF", "stroke": "#0891B2", "text_color": "#0E7490", "label": "10. UTILITY - COMPRESSED AIR"},
    "UTIL_ELEC": {"fill": "#FEF9C3", "stroke": "#CA8A04", "text_color": "#854D0E", "label": "11. UTILITY - ELECTRICAL"},
    "UTIL_WATER": {"fill": "#EFF6FF", "stroke": "#2563EB", "text_color": "#1D4ED8", "label": "12. UTILITY - WATER"},
    "UTIL_HVAC": {"fill": "#F5F3FF", "stroke": "#7C3AED", "text_color": "#5B21B6", "label": "13. UTILITY - HVAC"},
    
    # Auxiliary Row 3/4
    "SUBSTATION": {"fill": "#F1F5F9", "stroke": "#475569", "text_color": "#1E293B", "label": "14. POWER SUBSTATION"},
    "COMPRESSOR": {"fill": "#F1F5F9", "stroke": "#475569", "text_color": "#1E293B", "label": "15. COMPRESSOR ROOM"},
    "OFFICES": {"fill": "#F1F5F9", "stroke": "#475569", "text_color": "#1E293B", "label": "16. EXECUTIVE OFFICES"},
    "RD": {"fill": "#F1F5F9", "stroke": "#475569", "text_color": "#1E293B", "label": "17. ENGINEERING R&D"},
    
    # Row 4
    "STRUCT_AIR": {"fill": "#EFF6FF", "stroke": "#2563EB", "text_color": "#1D4ED8", "label": "18. STRUCTURAL COMPRESSED AIR"},
    "WELDING": {"fill": "#EDE9FE", "stroke": "#8B5CF6", "text_color": "#5B21B6", "label": "19. WELDING"},
    "UB_ASSEMBLY": {"fill": "#F5F3FF", "stroke": "#7C3AED", "text_color": "#5B21B6", "label": "22. U/B ASSEMBLY"},
    
    # Row 5
    "MAT_HANDLING": {"fill": "#FEF9C3", "stroke": "#EAB308", "text_color": "#A16207", "label": "21. MATERIAL HANDLING"},
    "QA_LAB": {"fill": "#DCFCE7", "stroke": "#22C55E", "text_color": "#15803D", "label": "22. QUALITY ASSURANCE LAB"},
    "MAT_INWARD": {"fill": "#DCFCE7", "stroke": "#22C55E", "text_color": "#15803D", "label": "23. MATERIAL RECEIVING & INWARD STAGING"},
}

def get_equipment_data():
    """
    Define complete checklist of equipment items exactly matching the diagram.
    """
    return {
        "PAINT_SHOP": [
            {"id": "SP-01", "name": "Surface Treatment 1", "cat": "Surface Treatment", "power": 15, "air": "100 CFM", "water": "20 LPM", "space": 80, "cost": 450000},
            {"id": "SP-02", "name": "Surface Treatment 2", "cat": "Surface Treatment", "power": 15, "air": "100 CFM", "water": "20 LPM", "space": 80, "cost": 450000},
            {"id": "PB-01", "name": "Primer Booth 1", "cat": "Primer Booth", "power": 30, "air": "400 CFM", "water": "NA", "space": 120, "cost": 1200000},
            {"id": "PB-02", "name": "Primer Booth 2", "cat": "Primer Booth", "power": 30, "air": "400 CFM", "water": "NA", "space": 120, "cost": 1200000},
            {"id": "PT-01", "name": "Paint Booth 1", "cat": "Paint Booth", "power": 45, "air": "600 CFM", "water": "10 LPM", "space": 150, "cost": 1800000},
            {"id": "PT-02", "name": "Paint Booth 2", "cat": "Paint Booth", "power": 45, "air": "600 CFM", "water": "10 LPM", "space": 150, "cost": 1800000},
            {"id": "CO-01", "name": "Curing Oven 1", "cat": "Curing Oven", "power": 60, "air": "NA", "water": "NA", "space": 180, "cost": 2200000},
            {"id": "CO-02", "name": "Curing Oven 2", "cat": "Curing Oven", "power": 60, "air": "NA", "water": "NA", "space": 180, "cost": 2200000},
            {"id": "PS-01", "name": "Paint Support 1", "cat": "Paint Support", "power": 5, "air": "50 CFM", "water": "NA", "space": 40, "cost": 150000},
            {"id": "PS-02", "name": "Paint Support 2", "cat": "Paint Support", "power": 5, "air": "50 CFM", "water": "NA", "space": 40, "cost": 150000},
            {"id": "PS-03", "name": "Paint Support 3", "cat": "Paint Support", "power": 5, "air": "50 CFM", "water": "NA", "space": 40, "cost": 150000},
            {"id": "PS-04", "name": "Paint Support 4", "cat": "Paint Support", "power": 5, "air": "50 CFM", "water": "NA", "space": 40, "cost": 150000},
        ],
        "BODY_ASSEMBLY": [
            {"id": "FA-01", "name": "Frame Assembly 1", "cat": "Frame Assembly", "power": 11, "air": "150 CFM", "water": "NA", "space": 90, "cost": 350000},
            {"id": "FA-02", "name": "Frame Assembly 2", "cat": "Frame Assembly", "power": 11, "air": "150 CFM", "water": "NA", "space": 90, "cost": 350000},
            {"id": "BA-01", "name": "Body Assembly 1", "cat": "Body Assembly", "power": 22, "air": "200 CFM", "water": "NA", "space": 120, "cost": 650000},
            {"id": "BA-02", "name": "Body Assembly 2", "cat": "Body Assembly", "power": 22, "air": "200 CFM", "water": "NA", "space": 120, "cost": 650000},
            {"id": "BA-03", "name": "Body Assembly 3", "cat": "Body Assembly", "power": 22, "air": "200 CFM", "water": "NA", "space": 120, "cost": 650000},
            {"id": "BA-04", "name": "Body Assembly 4", "cat": "Body Assembly", "power": 22, "air": "200 CFM", "water": "NA", "space": 120, "cost": 650000},
            {"id": "SA-01", "name": "Roof & Side Assembly 1", "cat": "Roof & Side Assembly", "power": 15, "air": "100 CFM", "water": "NA", "space": 100, "cost": 450000},
            {"id": "SA-02", "name": "Roof & Side Assembly 2", "cat": "Roof & Side Assembly", "power": 15, "air": "100 CFM", "water": "NA", "space": 100, "cost": 450000},
            {"id": "PF-01", "name": "Panel Fitting 1", "cat": "Panel Fitting", "power": 7.5, "air": "80 CFM", "water": "NA", "space": 80, "cost": 250000},
            {"id": "PF-02", "name": "Panel Fitting 2", "cat": "Panel Fitting", "power": 7.5, "air": "80 CFM", "water": "NA", "space": 80, "cost": 250000},
            {"id": "PF-03", "name": "Panel Fitting 3", "cat": "Panel Fitting", "power": 7.5, "air": "80 CFM", "water": "NA", "space": 80, "cost": 250000},
            {"id": "AL-01", "name": "Main Assembly Line 1", "cat": "Assembly Line", "power": 30, "air": "300 CFM", "water": "NA", "space": 200, "cost": 1500000},
            {"id": "AL-02", "name": "Main Assembly Line 2", "cat": "Assembly Line", "power": 30, "air": "300 CFM", "water": "NA", "space": 200, "cost": 1500000},
            {"id": "AL-03", "name": "Main Assembly Line 3", "cat": "Assembly Line", "power": 30, "air": "300 CFM", "water": "NA", "space": 200, "cost": 1500000},
            {"id": "AL-04", "name": "Main Assembly Line 4", "cat": "Assembly Line", "power": 30, "air": "300 CFM", "water": "NA", "space": 200, "cost": 1500000},
            {"id": "AL-05", "name": "Main Assembly Line 5", "cat": "Assembly Line", "power": 30, "air": "300 CFM", "water": "NA", "space": 200, "cost": 1500000},
        ],
        "PREP_FAB": [
            {"id": "SS-01", "name": "Steel Storage Rack 1", "cat": "Steel Storage", "power": "NA", "air": "NA", "water": "NA", "space": 150, "cost": 100000},
            {"id": "SS-02", "name": "Steel Storage Rack 2", "cat": "Steel Storage", "power": "NA", "air": "NA", "water": "NA", "space": 150, "cost": 100000},
            {"id": "SS-03", "name": "Steel Storage Rack 3", "cat": "Steel Storage", "power": "NA", "air": "NA", "water": "NA", "space": 150, "cost": 100000},
            {"id": "SS-04", "name": "Steel Storage Rack 4", "cat": "Steel Storage", "power": "NA", "air": "NA", "water": "NA", "space": 150, "cost": 100000},
            {"id": "CT-01", "name": "Cutting Machine 1", "cat": "Cutting Area", "power": 15, "air": "150 CFM", "water": "NA", "space": 120, "cost": 850000},
            {"id": "CT-02", "name": "Cutting Machine 2", "cat": "Cutting Area", "power": 15, "air": "150 CFM", "water": "NA", "space": 120, "cost": 850000},
            {"id": "CT-03", "name": "Cutting Machine 3", "cat": "Cutting Area", "power": 15, "air": "150 CFM", "water": "NA", "space": 120, "cost": 850000},
            {"id": "BD-01", "name": "Bending Press 1", "cat": "Bending Area", "power": 22, "air": "NA", "water": "NA", "space": 140, "cost": 1100000},
            {"id": "BD-02", "name": "Bending Press 2", "cat": "Bending Area", "power": 22, "air": "NA", "water": "NA", "space": 140, "cost": 1100000},
            {"id": "BD-03", "name": "Bending Press 3", "cat": "Bending Area", "power": 22, "air": "NA", "water": "NA", "space": 140, "cost": 1100000},
            {"id": "WD-01", "name": "Welding Station 1", "cat": "Welding Area", "power": 15, "air": "50 CFM", "water": "NA", "space": 60, "cost": 200000},
            {"id": "WD-02", "name": "Welding Station 2", "cat": "Welding Area", "power": 15, "air": "50 CFM", "water": "NA", "space": 60, "cost": 200000},
            {"id": "WD-03", "name": "Welding Station 3", "cat": "Welding Area", "power": 15, "air": "50 CFM", "water": "NA", "space": 60, "cost": 200000},
            {"id": "WD-04", "name": "Welding Station 4", "cat": "Welding Area", "power": 15, "air": "50 CFM", "water": "NA", "space": 60, "cost": 200000},
            {"id": "FL-01", "name": "Fabrication Line 1", "cat": "Fabrication Line", "power": 30, "air": "250 CFM", "water": "NA", "space": 250, "cost": 1300000},
            {"id": "FL-02", "name": "Fabrication Line 2", "cat": "Fabrication Line", "power": 30, "air": "250 CFM", "water": "NA", "space": 250, "cost": 1300000},
            {"id": "FL-03", "name": "Fabrication Line 3", "cat": "Fabrication Line", "power": 30, "air": "250 CFM", "water": "NA", "space": 250, "cost": 1300000},
            {"id": "FL-04", "name": "Fabrication Line 4", "cat": "Fabrication Line", "power": 30, "air": "250 CFM", "water": "NA", "space": 250, "cost": 1300000},
        ],
        "RAW_MAT": [
            {"id": "RF-01", "name": "Receiving Bay Dock 1", "cat": "Receiving Bay", "power": "NA", "air": "NA", "water": "NA", "space": 300, "cost": 150000},
            {"id": "RF-02", "name": "Receiving Bay Dock 2", "cat": "Receiving Bay", "power": "NA", "air": "NA", "water": "NA", "space": 300, "cost": 150000},
            {"id": "RM-01", "name": "Raw Material Storage A", "cat": "Raw Material Storage", "power": "NA", "air": "NA", "water": "NA", "space": 500, "cost": 200000},
            {"id": "RM-02", "name": "Raw Material Storage B", "cat": "Raw Material Storage", "power": "NA", "air": "NA", "water": "NA", "space": 500, "cost": 200000},
            {"id": "RM-03", "name": "Raw Material Storage C", "cat": "Raw Material Storage", "power": "NA", "air": "NA", "water": "NA", "space": 500, "cost": 200000},
            {"id": "RM-04", "name": "Raw Material Storage D", "cat": "Raw Material Storage", "power": "NA", "air": "NA", "water": "NA", "space": 500, "cost": 200000},
        ],
        "FINISHING": [
            {"id": "IF-01", "name": "Interior Fitting 1", "cat": "Interior Fitting", "power": 7.5, "air": "100 CFM", "water": "NA", "space": 100, "cost": 250000},
            {"id": "IF-02", "name": "Interior Fitting 2", "cat": "Interior Fitting", "power": 7.5, "air": "100 CFM", "water": "NA", "space": 100, "cost": 250000},
            {"id": "EW-01", "name": "Electrical & Wiring Station 1", "cat": "Electrical & Wiring", "power": 10, "air": "NA", "water": "NA", "space": 80, "cost": 300000},
            {"id": "EW-02", "name": "Electrical & Wiring Station 2", "cat": "Electrical & Wiring", "power": 10, "air": "NA", "water": "NA", "space": 80, "cost": 300000},
            {"id": "MF-01", "name": "Mechanical Fitment 1", "cat": "Mechanical Fitment", "power": 15, "air": "120 CFM", "water": "NA", "space": 120, "cost": 400000},
            {"id": "MF-02", "name": "Mechanical Fitment 2", "cat": "Mechanical Fitment", "power": 15, "air": "120 CFM", "water": "NA", "space": 120, "cost": 400000},
            {"id": "FA-01", "name": "Final Assembly Station 1", "cat": "Final Assembly", "power": 30, "air": "250 CFM", "water": "NA", "space": 180, "cost": 1200000},
            {"id": "FA-02", "name": "Final Assembly Station 2", "cat": "Final Assembly", "power": 30, "air": "250 CFM", "water": "NA", "space": 180, "cost": 1200000},
            {"id": "FN-01", "name": "Finishing Line 1", "cat": "Finishing Line", "power": 22, "air": "200 CFM", "water": "NA", "space": 200, "cost": 950000},
            {"id": "FN-02", "name": "Finishing Line 2", "cat": "Finishing Line", "power": 22, "air": "200 CFM", "water": "NA", "space": 200, "cost": 950000},
            {"id": "FN-03", "name": "Finishing Line 3", "cat": "Finishing Line", "power": 22, "air": "200 CFM", "water": "NA", "space": 200, "cost": 950000},
        ],
        "QUALITY_TEST": [
            {"id": "QT-01", "name": "Functional Testing Bay 1", "cat": "Functional Test", "power": 37, "air": "150 CFM", "water": "NA", "space": 180, "cost": 2100000},
            {"id": "QT-02", "name": "Functional Testing Bay 2", "cat": "Functional Test", "power": 37, "air": "150 CFM", "water": "NA", "space": 180, "cost": 2100000},
            {"id": "RT-01", "name": "Road Test Track 1", "cat": "Road Test", "power": "NA", "air": "NA", "water": "NA", "space": 800, "cost": 500000},
            {"id": "RT-02", "name": "Road Test Track 2", "cat": "Road Test", "power": "NA", "air": "NA", "water": "NA", "space": 800, "cost": 500000},
            {"id": "TS-01", "name": "Testing Support Station 1", "cat": "Test Support", "power": 5, "air": "50 CFM", "water": "NA", "space": 50, "cost": 150000},
            {"id": "TS-02", "name": "Testing Support Station 2", "cat": "Test Support", "power": 5, "air": "50 CFM", "water": "NA", "space": 50, "cost": 150000},
        ],
        "INSPECTION": [
            {"id": "IQ-01", "name": "Inspection Bay Station 1", "cat": "Inspection Bay", "power": 7.5, "air": "50 CFM", "water": "NA", "space": 100, "cost": 250000},
            {"id": "IQ-02", "name": "Inspection Bay Station 2", "cat": "Inspection Bay", "power": 7.5, "air": "50 CFM", "water": "NA", "space": 100, "cost": 250000},
            {"id": "IQ-03", "name": "Inspection Bay Station 3", "cat": "Inspection Bay", "power": 7.5, "air": "50 CFM", "water": "NA", "space": 100, "cost": 250000},
            {"id": "IQ-04", "name": "Inspection Bay Station 4", "cat": "Inspection Bay", "power": 7.5, "air": "50 CFM", "water": "NA", "space": 100, "cost": 250000},
            {"id": "DR-01", "name": "Documentation & Records Cabin 1", "cat": "Documentation Office", "power": 3, "air": "NA", "water": "NA", "space": 60, "cost": 75000},
            {"id": "DR-02", "name": "Documentation & Records Cabin 2", "cat": "Documentation Office", "power": 3, "air": "NA", "water": "NA", "space": 60, "cost": 75000},
        ],
        "DISPATCH": [
            {"id": "FG-01", "name": "Finished Goods Yard 1", "cat": "Finished Goods Storage", "power": "NA", "air": "NA", "water": "NA", "space": 400, "cost": 100000},
            {"id": "FG-02", "name": "Finished Goods Yard 2", "cat": "Finished Goods Storage", "power": "NA", "air": "NA", "water": "NA", "space": 400, "cost": 100000},
            {"id": "FG-03", "name": "Finished Goods Yard 3", "cat": "Finished Goods Storage", "power": "NA", "air": "NA", "water": "NA", "space": 400, "cost": 100000},
            {"id": "FG-04", "name": "Finished Goods Yard 4", "cat": "Finished Goods Storage", "power": "NA", "air": "NA", "water": "NA", "space": 400, "cost": 100000},
            {"id": "FG-05", "name": "Finished Goods Yard 5", "cat": "Finished Goods Storage", "power": "NA", "air": "NA", "water": "NA", "space": 400, "cost": 100000},
            {"id": "PD-01", "name": "Pre-Dispatch Prep Area 1", "cat": "Pre-Dispatch Area", "power": 11, "air": "100 CFM", "water": "NA", "space": 150, "cost": 300000},
            {"id": "PD-02", "name": "Pre-Dispatch Prep Area 2", "cat": "Pre-Dispatch Area", "power": 11, "air": "100 CFM", "water": "NA", "space": 150, "cost": 300000},
            {"id": "DB-01", "name": "Dispatch Bay Dock 1", "cat": "Dispatch Bay", "power": "NA", "air": "NA", "water": "NA", "space": 250, "cost": 150000},
            {"id": "DB-02", "name": "Dispatch Bay Dock 2", "cat": "Dispatch Bay", "power": "NA", "air": "NA", "water": "NA", "space": 250, "cost": 150000},
        ],
        "MAINT_STORAGE": [
            {"id": "MW-01", "name": "Maintenance Station 1", "cat": "Maintenance Workshop", "power": 15, "air": "100 CFM", "water": "NA", "space": 120, "cost": 350000},
            {"id": "MW-02", "name": "Maintenance Station 2", "cat": "Maintenance Workshop", "power": 15, "air": "100 CFM", "water": "NA", "space": 120, "cost": 350000},
            {"id": "MW-03", "name": "Maintenance Station 3", "cat": "Maintenance Workshop", "power": 15, "air": "100 CFM", "water": "NA", "space": 120, "cost": 350000},
            {"id": "TR-01", "name": "Tool Room Cabinet A", "cat": "Tool Room", "power": "NA", "air": "NA", "water": "NA", "space": 80, "cost": 150000},
            {"id": "TR-02", "name": "Tool Room Cabinet B", "cat": "Tool Room", "power": "NA", "air": "NA", "water": "NA", "space": 80, "cost": 150000},
            {"id": "TR-03", "name": "Tool Room Cabinet C", "cat": "Tool Room", "power": "NA", "air": "NA", "water": "NA", "space": 80, "cost": 150000},
            {"id": "SP-01", "name": "Spare Parts Rack A", "cat": "Spare Parts Store", "power": "NA", "air": "NA", "water": "NA", "space": 100, "cost": 180000},
            {"id": "SP-02", "name": "Spare Parts Rack B", "cat": "Spare Parts Store", "power": "NA", "air": "NA", "water": "NA", "space": 100, "cost": 180000},
            {"id": "SP-03", "name": "Spare Parts Rack C", "cat": "Spare Parts Store", "power": "NA", "air": "NA", "water": "NA", "space": 100, "cost": 180000},
        ],
        "UTIL_AIR": [
            {"id": "CA-01", "name": "Air Compressor 1", "cat": "Compressed Air", "power": 45, "air": "500 CFM", "water": "NA", "space": 100, "cost": 1100000},
            {"id": "CA-02", "name": "Air Compressor 2", "cat": "Compressed Air", "power": 45, "air": "500 CFM", "water": "NA", "space": 100, "cost": 1100000},
            {"id": "CA-03", "name": "Air Compressor 3", "cat": "Compressed Air", "power": 45, "air": "500 CFM", "water": "NA", "space": 100, "cost": 1100000},
            {"id": "CA-04", "name": "Air Compressor 4", "cat": "Compressed Air", "power": 45, "air": "500 CFM", "water": "NA", "space": 100, "cost": 1100000},
            {"id": "CA-05", "name": "Air Compressor 5", "cat": "Compressed Air", "power": 45, "air": "500 CFM", "water": "NA", "space": 100, "cost": 1100000},
        ],
        "UTIL_ELEC": [
            {"id": "EL-01", "name": "Transformer LT Panel 1", "cat": "Electrical Utility", "power": 1500, "air": "NA", "water": "NA", "space": 180, "cost": 3200000},
            {"id": "EL-02", "name": "Transformer LT Panel 2", "cat": "Electrical Utility", "power": 1500, "air": "NA", "water": "NA", "space": 180, "cost": 3200000},
            {"id": "EL-03", "name": "Capacitor Bank 1", "cat": "Electrical Utility", "power": "NA", "air": "NA", "water": "NA", "space": 80, "cost": 650000},
            {"id": "EL-04", "name": "Capacitor Bank 2", "cat": "Electrical Utility", "power": "NA", "air": "NA", "water": "NA", "space": 80, "cost": 650000},
            {"id": "EL-05", "name": "Bus Duct Power Line", "cat": "Electrical Utility", "power": "NA", "air": "NA", "water": "NA", "space": 120, "cost": 900000},
        ],
        "UTIL_WATER": [
            {"id": "WT-01", "name": "Water Transfer Pump 1", "cat": "Water Utility", "power": 22, "air": "NA", "water": "500 LPM", "space": 50, "cost": 280000},
            {"id": "WT-02", "name": "Water Transfer Pump 2", "cat": "Water Utility", "power": 22, "air": "NA", "water": "500 LPM", "space": 50, "cost": 280000},
            {"id": "WT-03", "name": "ETP Water Pump A", "cat": "Water Utility", "power": 15, "air": "NA", "water": "300 LPM", "space": 40, "cost": 190000},
            {"id": "WT-04", "name": "ETP Water Pump B", "cat": "Water Utility", "power": 15, "air": "NA", "water": "300 LPM", "space": 40, "cost": 190000},
            {"id": "WT-05", "name": "Hydropneumatic Booster", "cat": "Water Utility", "power": 18, "air": "NA", "water": "400 LPM", "space": 60, "cost": 450000},
        ],
        "UTIL_HVAC": [
            {"id": "HV-01", "name": "HVAC Chiller Unit 1", "cat": "HVAC Utility", "power": 110, "air": "NA", "water": "150 LPM", "space": 250, "cost": 4200000},
            {"id": "HV-02", "name": "HVAC Chiller Unit 2", "cat": "HVAC Utility", "power": 110, "air": "NA", "water": "150 LPM", "space": 250, "cost": 4200000},
        ],
        "STRUCT_AIR": [
            {"id": "SF-01", "name": "CNC Plasma Cutting Machine", "cat": "Structural Fabrication", "power": 15, "air": "600 CFM", "water": "NA", "space": 400, "cost": 1500000},
            {"id": "SF-02", "name": "Fiber Laser Cutting Machine", "cat": "Structural Fabrication", "power": 25, "air": "500 CFM", "water": "NA", "space": 500, "cost": 2800000},
            {"id": "SF-03", "name": "Hydraulic Shearing Machine", "cat": "Structural Fabrication", "power": 11, "air": "NA", "water": "NA", "space": 200, "cost": 900000},
            {"id": "SF-04", "name": "CNC Press Brake", "cat": "Structural Fabrication", "power": 15, "air": "NA", "water": "NA", "space": 250, "cost": 1200000},
            {"id": "SF-05", "name": "Plate Rolling Machine", "cat": "Structural Fabrication", "power": 11, "air": "NA", "water": "NA", "space": 200, "cost": 800000},
        ],
        "WELDING": [
            {"id": "WL-01", "name": "MIG Welding Station", "cat": "Welding Shop", "power": 15, "air": "NA", "water": "NA", "space": 40, "cost": 150000},
            {"id": "WL-02", "name": "ARC Welding Station", "cat": "Welding Shop", "power": 12, "air": "NA", "water": "NA", "space": 35, "cost": 120000},
            {"id": "WL-03", "name": "Spot Welding Station", "cat": "Welding Shop", "power": 25, "air": "NA", "water": "NA", "space": 60, "cost": 350000},
            {"id": "WL-04", "name": "TIG Welding Station", "cat": "Welding Shop", "power": 10, "air": "Argon line", "water": "NA", "space": 40, "cost": 180000},
            {"id": "WL-05", "name": "Surface Preparation Grinder", "cat": "Welding Shop", "power": 5.5, "air": "NA", "water": "NA", "space": 50, "cost": 90000},
        ],
        "UB_ASSEMBLY": [
            {"id": "SA-01", "name": "Roof Sub-Assembly jig", "cat": "Sub Assembly", "power": 7.5, "air": "80 CFM", "water": "NA", "space": 120, "cost": 350000},
            {"id": "SA-02", "name": "Side Panel Sub-Assembly", "cat": "Sub Assembly", "power": 7.5, "air": "80 CFM", "water": "NA", "space": 120, "cost": 350000},
            {"id": "SA-03", "name": "Front Face Sub-Assembly", "cat": "Sub Assembly", "power": 7.5, "air": "80 CFM", "water": "NA", "space": 120, "cost": 350000},
            {"id": "SA-04", "name": "Rear End Sub-Assembly jig", "cat": "Sub Assembly", "power": 7.5, "air": "80 CFM", "water": "NA", "space": 120, "cost": 350000},
        ],
        "MAT_HANDLING": [
            {"id": "MH-01", "name": "Battery Forklift 3T", "cat": "Material Handling", "power": "NA", "air": "NA", "water": "NA", "space": 150, "cost": 850000},
            {"id": "MH-02", "name": "Battery Forklift 5T", "cat": "Material Handling", "power": "NA", "air": "NA", "water": "NA", "space": 180, "cost": 1150000},
            {"id": "MH-03", "name": "Pallet Truck Manual A", "cat": "Material Handling", "power": "NA", "air": "NA", "water": "NA", "space": 50, "cost": 45000},
            {"id": "MH-04", "name": "Pallet Truck Manual B", "cat": "Material Handling", "power": "NA", "air": "NA", "water": "NA", "space": 50, "cost": 45000},
            {"id": "MH-05", "name": "Electric Tugger 10T", "cat": "Material Handling", "power": "NA", "air": "NA", "water": "NA", "space": 120, "cost": 650000},
        ],
        "QA_LAB": [
            {"id": "QA-01", "name": "Spectrometer Material Analyzer", "cat": "Quality Assurance", "power": 7.5, "air": "NA", "water": "NA", "space": 80, "cost": 1800000},
            {"id": "QA-02", "name": "Universal Testing Machine 100T", "cat": "Quality Assurance", "power": 11, "air": "NA", "water": "NA", "space": 100, "cost": 2200000},
            {"id": "QA-03", "name": "Hardness Tester Vicker/Brinell", "cat": "Quality Assurance", "power": 2.2, "air": "NA", "water": "NA", "space": 40, "cost": 350000},
            {"id": "QA-04", "name": "Ultrasonic Defect Detector", "cat": "Quality Assurance", "power": "NA", "air": "NA", "water": "NA", "space": 30, "cost": 450000},
            {"id": "QA-05", "name": "QA Control Terminal Room", "cat": "Quality Assurance", "power": 3, "air": "NA", "water": "NA", "space": 60, "cost": 150000},
        ],
        "MAT_INWARD": [
            {"id": "MR-01", "name": "Inward Staging Dock A", "cat": "Inward Staging", "power": "NA", "air": "NA", "water": "NA", "space": 250, "cost": 100000},
            {"id": "MR-02", "name": "Inward Staging Dock B", "cat": "Inward Staging", "power": "NA", "air": "NA", "water": "NA", "space": 250, "cost": 100000},
            {"id": "MR-03", "name": "Inward Staging Area C", "cat": "Inward Staging", "power": "NA", "air": "NA", "water": "NA", "space": 250, "cost": 100000},
            {"id": "MR-04", "name": "Inward Staging Area D", "cat": "Inward Staging", "power": "NA", "air": "NA", "water": "NA", "space": 250, "cost": 100000},
            {"id": "MR-05", "name": "Inward Staging Area E", "cat": "Inward Staging", "power": "NA", "air": "NA", "water": "NA", "space": 250, "cost": 100000},
        ]
    }

def generate():
    eq_data = get_equipment_data()
    
    # Define Layout coordinates for all blocks on A1 canvas (841 x 594)
    # Align Columns perfectly:
    # Col 1: X=25, W=150
    # Col 2: X=185, W=150
    # Col 3: X=345, W=150
    # Col 4: X=505, W=150
    # Col 5: X=665, W=150
    
    zones = [
        # --- ROW 1 (Y: 45 to 130, Height: 85) ---
        {"id": "PAINT_SHOP", "x": 20, "y": 45, "w": 150, "h": 85, "type": "department", "name": "Painting"},
        {"id": "BODY_ASSEMBLY", "x": 180, "y": 45, "w": 155, "h": 85, "type": "department", "name": "Body Assembly"},
        {"id": "PREP_FAB", "x": 345, "y": 45, "w": 150, "h": 85, "type": "department", "name": "Structural Fabrication"},
        {"id": "RAW_MAT", "x": 505, "y": 45, "w": 315, "h": 85, "type": "department", "name": "Material Handling"},  # Spans Col 4 & 5
        
        # --- ROW 2 (Y: 140 to 225, Height: 85) ---
        {"id": "FINISHING", "x": 20, "y": 140, "w": 150, "h": 85, "type": "department", "name": "Final Assembly"},
        {"id": "QUALITY_TEST", "x": 180, "y": 140, "w": 155, "h": 85, "type": "department", "name": "Inspection"},
        {"id": "INSPECTION", "x": 345, "y": 140, "w": 110, "h": 85, "type": "department", "name": "Inspection"},
        {"id": "DISPATCH", "x": 465, "y": 140, "w": 145, "h": 85, "type": "department", "name": "Material Handling"},
        {"id": "MAINT_STORAGE", "x": 620, "y": 140, "w": 200, "h": 85, "type": "department", "name": "Material Handling"},
        
        # --- ROW 3 (Y: 235 to 295, Height: 60) ---
        {"id": "UTIL_AIR", "x": 20, "y": 235, "w": 150, "h": 60, "type": "department", "name": "Utility - Compressed Air"},
        {"id": "UTIL_ELEC", "x": 180, "y": 235, "w": 155, "h": 60, "type": "department", "name": "Utility - Electrical"},
        {"id": "UTIL_WATER", "x": 345, "y": 235, "w": 110, "h": 60, "type": "department", "name": "Utility - Water"},
        {"id": "UTIL_HVAC", "x": 465, "y": 235, "w": 95, "h": 60, "type": "department", "name": "Utility - HVAC"},
        {"id": "SUBSTATION", "x": 570, "y": 235, "w": 75, "h": 60, "type": "department", "name": "Utility - Electrical"},
        {"id": "COMPRESSOR", "x": 655, "y": 235, "w": 75, "h": 60, "type": "department", "name": "Utility - Compressed Air"},
        {"id": "OFFICES", "x": 740, "y": 235, "w": 80, "h": 60, "type": "department", "name": "Executive Offices"},
        
        # --- ROW 4 (Y: 305 to 365, Height: 60) ---
        {"id": "STRUCT_AIR", "x": 20, "y": 305, "w": 150, "h": 60, "type": "department", "name": "Utility - Compressed Air"},
        {"id": "WELDING", "x": 180, "y": 305, "w": 155, "h": 60, "type": "department", "name": "Welding"},
        {"id": "UB_ASSEMBLY", "x": 345, "y": 305, "w": 135, "h": 60, "type": "department", "name": "Body Assembly"},
        {"id": "RD", "x": 490, "y": 305, "w": 120, "h": 60, "type": "department", "name": "Engineering R&D"},
        
        # --- ROW 5 (Y: 375 to 435, Height: 60) ---
        {"id": "MAT_HANDLING", "x": 20, "y": 375, "w": 150, "h": 60, "type": "department", "name": "Material Handling"},
        {"id": "QA_LAB", "x": 180, "y": 375, "w": 155, "h": 60, "type": "department", "name": "Quality Assurance"},
        {"id": "MAT_INWARD", "x": 345, "y": 375, "w": 150, "h": 60, "type": "department", "name": "Material Handling"},
    ]

    lines = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append(f'<svg xmlns="http://www.w3.org/2000/svg" '
                 f'width="{PAGE_W}" height="{PAGE_H}" '
                 f'viewBox="0 0 {PAGE_W} {PAGE_H}">')

    # Styles
    lines.append('<style>')
    lines.append('''
  .svg-object { cursor: pointer; }
  .svg-object:hover { filter: brightness(0.92); }
  .layer-building { stroke-width: 1px; }
  .layer-department { stroke-width: 0.6px; }
  .layer-equipment { stroke-width: 0.4px; }
  .grid-line { stroke: #e2e8f0; stroke-width: 0.15px; stroke-dasharray: 2,2; }
  .title-text { font-family: \'Inter\', Arial, sans-serif; font-weight: 700; }
  .label-text { font-family: \'Inter\', Arial, sans-serif; pointer-events: none; }
  .sublabel-text { font-family: \'Inter\', Arial, sans-serif; pointer-events: none; }
  .eq-box { rx: 1.5; ry: 1.5; }
  .eq-id { font-family: \'JetBrains Mono\', \'Consolas\', monospace; font-weight: 700; }
  .eq-name { font-family: \'Inter\', Arial, sans-serif; font-weight: 400; }
    ''')
    lines.append('</style>')

    # Arrow Defs
    lines.append('<defs>')
    lines.append('<marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">')
    lines.append('<path d="M 0 0 L 10 5 L 0 10 z" fill="#475569" />')
    lines.append('</marker>')
    lines.append('</defs>')

    # Background
    lines.append(f'<rect x="0" y="0" width="{PAGE_W}" height="{PAGE_H}" fill="#FAFAFA" />')

    # Border Margin
    lines.append(f'<rect x="{MARGIN}" y="{MARGIN}" '
                 f'width="{PAGE_W - 2*MARGIN}" height="{PAGE_H - 2*MARGIN}" '
                 f'fill="none" stroke="#CBD5E1" stroke-width="0.5" />')

    # Grid lines
    lines.append('<g id="grid_layer" class="layer-grid" opacity="0.5">')
    for gx in range(30, PAGE_W - MARGIN, 30):
        lines.append(f'<line x1="{gx}" y1="{MARGIN}" x2="{gx}" y2="{PAGE_H - MARGIN}" class="grid-line" />')
    for gy in range(30, PAGE_H - MARGIN, 30):
        lines.append(f'<line x1="{MARGIN}" y1="{gy}" x2="{PAGE_W - MARGIN}" y2="{gy}" class="grid-line" />')
    lines.append('</g>')

    # Setback labels
    lines.append(f'<text x="{PAGE_W/2}" y="32" class="label-text" font-size="5" text-anchor="middle" fill="#64748B" font-weight="bold">15.30M WIDE REAR SETBACK</text>')
    lines.append(f'<text x="{PAGE_W/2}" y="{PAGE_H - 72}" class="label-text" font-size="5" text-anchor="middle" fill="#64748B" font-weight="bold">20M WIDE FRONT SETBACK</text>')

    # Road & Parking Block
    lines.append('<g id="roads_layer" class="layer-roads">')
    lines.append(f'<rect x="{MARGIN}" y="{PAGE_H - 65}" width="{PAGE_W - 2*MARGIN}" height="32" fill="#E2E8F0" stroke="#94A3B8" stroke-width="0.5" />')
    lines.append(f'<text x="{PAGE_W/2}" y="{PAGE_H - 45}" class="title-text" font-size="8" fill="#475569" text-anchor="middle">102950 ROAD 18M WIDE</text>')
    
    # Parking spaces
    for p in range(15):
        px = 120 + p * 35
        if px + 30 > PAGE_W - 120:
            break
        lines.append(f'<rect x="{px}" y="{PAGE_H - 65}" width="30" height="8" fill="#F1F5F9" stroke="#94A3B8" stroke-width="0.2" rx="0.5" />')
        lines.append(f'<text x="{px+15}" y="{PAGE_H - 60}" class="sublabel-text" font-size="3" text-anchor="middle" fill="#64748B">P{p+1}</text>')
    
    # Parking label
    lines.append(f'<text x="95" y="{PAGE_H - 60}" class="label-text" font-size="3.5" font-weight="bold" fill="#64748B" text-anchor="middle">36 NOS. CAR PARKING</text>')
    lines.append(f'<text x="440" y="{PAGE_H - 60}" class="label-text" font-size="3.5" font-weight="bold" fill="#64748B" text-anchor="middle">36 NOS. CAR PARKING</text>')
    lines.append(f'<text x="690" y="{PAGE_H - 60}" class="label-text" font-size="3.5" font-weight="bold" fill="#64748B" text-anchor="middle">36 NOS. CAR PARKING</text>')

    # Out & In Gates
    lines.append(f'<rect x="25" y="{PAGE_H - 68}" width="35" height="12" fill="#CBD5E1" stroke="#475569" stroke-width="0.4" rx="1" />')
    lines.append(f'<text x="42.5" y="{PAGE_H - 60}" class="label-text" font-size="4" font-weight="bold" text-anchor="middle" fill="#B91C1C">MAIN GATE</text>')
    lines.append(f'<rect x="{PAGE_W - 65}" y="{PAGE_H - 68}" width="35" height="12" fill="#CBD5E1" stroke="#475569" stroke-width="0.4" rx="1" />')
    lines.append(f'<text x="{PAGE_W - 47.5}" y="{PAGE_H - 60}" class="label-text" font-size="4" font-weight="bold" text-anchor="middle" fill="#15803D">MAIN GATE</text>')
    lines.append('</g>')

    # UG Water Tank top right
    lines.append('<g id="ug_water_tank">')
    lines.append(f'<rect x="{PAGE_W - 165}" y="20" width="75" height="18" fill="#EFF6FF" stroke="#2563EB" stroke-width="0.5" rx="1" />')
    lines.append(f'<text x="{PAGE_W - 127.5}" y="27" class="label-text" font-size="3.5" text-anchor="middle" font-weight="bold" fill="#1D4ED8">U.G. WATER TANK FOR DOMESTIC &amp; FIRE</text>')
    lines.append(f'<text x="{PAGE_W - 127.5}" y="33" class="sublabel-text" font-size="3" text-anchor="middle" fill="#1D4ED8">WATER CAPACITY 180000 LTRS (15M X 4M X 3M)</text>')
    lines.append('</g>')

    # Draw Flow Arrows between Production Zones
    lines.append('<g id="flow_arrows" opacity="0.7">')
    # Row 1 workflow right-to-left: Raw Mat (505) -> Prep Fab (345) -> Body Assy (180) -> Paint Shop (20)
    lines.append(f'<line x1="505" y1="87" x2="500" y2="87" stroke="#475569" stroke-width="1.2" marker-end="url(#arrow)" />')
    lines.append(f'<line x1="345" y1="87" x2="340" y2="87" stroke="#475569" stroke-width="1.2" marker-end="url(#arrow)" />')
    lines.append(f'<line x1="180" y1="87" x2="175" y2="87" stroke="#475569" stroke-width="1.2" marker-end="url(#arrow)" />')
    
    # Flow from Paint Shop (Row 1 left) to Finishing (Row 2 left)
    lines.append(f'<line x1="35" y1="130" x2="35" y2="135" stroke="#475569" stroke-width="1.2" marker-end="url(#arrow)" />')
    
    # Row 2 workflow left-to-right: Finishing (20) -> Quality Test (180) -> Inspection (345) -> Dispatch (465) -> Maint (620)
    lines.append(f'<line x1="170" y1="182" x2="175" y2="182" stroke="#475569" stroke-width="1.2" marker-end="url(#arrow)" />')
    lines.append(f'<line x1="335" y1="182" x2="340" y2="182" stroke="#475569" stroke-width="1.2" marker-end="url(#arrow)" />')
    lines.append(f'<line x1="455" y1="182" x2="460" y2="182" stroke="#475569" stroke-width="1.2" marker-end="url(#arrow)" />')
    lines.append(f'<line x1="610" y1="182" x2="615" y2="182" stroke="#475569" stroke-width="1.2" marker-end="url(#arrow)" />')
    lines.append('</g>')

    # Departments (Zones) Layer
    lines.append('<g id="departments_layer" class="layer-department">')
    for z in zones:
        style = ZONE_STYLE[z["id"]]
        lines.append(
            f'<rect id="{z["id"]}" class="svg-object layer-department" '
            f'data-type="department" data-code="{esc(z["id"])}" data-name="{esc(style["label"])}" '
            f'x="{z["x"]}" y="{z["y"]}" width="{z["w"]}" height="{z["h"]}" '
            f'fill="{style["fill"]}" stroke="{style["stroke"]}" stroke-width="0.8" rx="1.5" />'
        )
        lines.append(
            f'<text x="{z["x"] + z["w"]/2}" y="{z["y"] + 9}" class="label-text" '
            f'font-size="4.5" font-weight="bold" fill="{style["text_color"]}" text-anchor="middle">{esc(style["label"])}</text>'
        )
    lines.append('</g>')

    # Equipment & Instruments Placement
    lines.append('<g id="equipment_layer" class="layer-equipment">')
    metadata_objects = []

    def get_building_for_y(y: float) -> str:
        if y <= 50:
            return "Phase-3 (C)"
        elif y <= 150:
            return "Phase-2"
        else:
            return "Phase-1"

    # Map zones metadata
    for z in zones:
        style = ZONE_STYLE[z["id"]]
        bld_name = get_building_for_y(z["y"])
        metadata_objects.append({
            "svg_id": z["id"],
            "guid": f"DEP-{len(metadata_objects)+1:06d}",
            "type": "department",
            "code": z["id"],
            "name": style["label"],
            "building": bld_name,
            "department": z["name"],
            "status": "ACTIVE",
            "x": z["x"],
            "y": z["y"],
            "width": z["w"],
            "height": z["h"]
        })

    # Position equipment in sub-grids inside each department box
    for z in zones:
        eq_list = eq_data.get(z["id"], [])
        if not eq_list:
            continue
        
        # Calculate sub-grid coordinates
        padding_top = 13
        padding_bottom = 3
        padding_left = 3
        padding_right = 3
        
        inner_w = z["w"] - padding_left - padding_right
        inner_h = z["h"] - padding_top - padding_bottom
        
        # Select best column count based on item count
        count = len(eq_list)
        if count <= 4:
            cols = count
        elif count <= 6:
            cols = 3
        elif count <= 10:
            cols = 5
        elif count <= 12:
            cols = 4
        else:
            cols = 5
            
        rows = (count + cols - 1) // cols
        
        cell_w = inner_w / cols
        cell_h = inner_h / rows
        gap = 1.0
        
        for idx, eq in enumerate(eq_list):
            c_idx = idx % cols
            r_idx = idx // cols
            
            ex = z["x"] + padding_left + c_idx * cell_w + gap/2
            ey = z["y"] + padding_top + r_idx * cell_h + gap/2
            ew = cell_w - gap
            eh = cell_h - gap
            
            # Use unique svg_id: `{zone_id}_{eq_id}`
            sid = svg_id(f"{z['id']}_{eq['id']}")
            style = ZONE_STYLE[z["id"]]
            
            # Box
            lines.append(
                f'<rect id="{sid}" class="svg-object layer-equipment eq-box" '
                f'data-type="equipment" data-code="{esc(eq["id"])}" data-name="{esc(eq["name"])}" '
                f'data-layer="equipment" '
                f'data-category="{esc(eq["cat"])}" '
                f'data-building="{esc(get_building_for_y(z["y"]))}" '
                f'data-power="{esc(eq["power"])}" '
                f'data-air="{esc(eq["air"])}" '
                f'data-water="{esc(eq["water"])}" '
                f'data-space="{esc(eq["space"])}" '
                f'data-cost="{esc(eq["cost"])}" '
                f'data-life="12" '
                f'data-qty="1" '
                f'data-capacity="Standard" '
                f'x="{ex:.1f}" y="{ey:.1f}" width="{ew:.1f}" height="{eh:.1f}" '
                f'fill="#FFFFFF" stroke="{style["stroke"]}" stroke-width="0.35" />'
            )
            
            # ID label (render original eq["id"])
            fs = min(4.0, ew * 0.18)
            lines.append(
                f'<text x="{ex + ew/2:.1f}" y="{ey + eh/2 + fs/3:.1f}" class="eq-id" '
                f'font-size="{fs:.1f}" text-anchor="middle" fill="{style["text_color"]}">{esc(eq["id"])}</text>'
            )
            
            # Add to metadata
            metadata_objects.append({
                "svg_id": sid,
                "guid": f"EQP-{len(metadata_objects)+1:06d}",
                "type": "equipment",
                "code": eq["id"],
                "name": eq["name"],
                "building": get_building_for_y(z["y"]),
                "department": eq["cat"],
                "status": "ACTIVE",
                "power_kw": eq["power"] if eq["power"] != "NA" else None,
                "air": eq["air"] if eq["air"] != "NA" else None,
                "water": eq["water"] if eq["water"] != "NA" else None,
                "floor_space_sqft": eq["space"],
                "unit_cost_inr": eq["cost"],
                "useful_life_years": 12,
                "quantity": 1,
                "capacity": "Standard",
                "x": ex,
                "y": ey,
                "width": ew,
                "height": eh
            })

    lines.append('</g>')

    # Title Block (Evolet Healthcare style)
    lines.append(f'<g id="title_block" transform="translate(565, 445)">')
    lines.append('<rect x="0" y="0" width="256" height="35" fill="#FFFFFF" stroke="#1E293B" stroke-width="0.6" rx="1" />')
    lines.append('<text x="8" y="9" class="title-text" font-size="5" fill="#0F172A">M/S EVOLET HEALTHCARE PVT LTD</text>')
    lines.append('<text x="8" y="16" class="label-text" font-size="3.2" fill="#334155">SITE PLAN OF PLOT NO. SP6-69, AT INDUSTRIAL AREA GHILOTH, DISTT. ALWAR, RAJASTHAN</text>')
    lines.append('<text x="8" y="23" class="sublabel-text" font-size="3" fill="#475569">EMAIL: INFO@EVOLETHEALTHCARE.COM | WEB: WWW.EVOLETHEALTHCARE.COM</text>')
    lines.append('<text x="8" y="30" class="sublabel-text" font-size="3" fill="#0284C7">DATE: 22-06-2026 | TOTAL AREA: 10414.26 SQ.MT (112099.10 SQ.FT)</text>')
    lines.append('</g>')

    lines.append('</svg>')

    # Write files
    svg_content = "\n".join(lines)
    OUTPUT_SVG.write_text(svg_content, encoding="utf-8")
    print(f"✅ Generated SVG: {OUTPUT_SVG} ({len(svg_content):,} bytes)")

    meta = {
        "version": "1.0",
        "layout": "GA001",
        "generated_at": "2026-07-27T06:23:00Z",
        "objects": metadata_objects
    }
    OUTPUT_META.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✅ Generated metadata: {OUTPUT_META} ({len(metadata_objects)} objects)")

if __name__ == "__main__":
    generate()
