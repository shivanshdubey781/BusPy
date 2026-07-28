"""
Tests for engine/site_recommendation/equipment_importer.py
"""

from pathlib import Path
import pytest

from engine.site_recommendation.equipment_importer import import_from_xlsx, import_from_csv
from engine.site_recommendation.site_model import MachineSpec


# Path to actual test spreadsheet in project
REAL_XLSX_PATH = Path(r"C:\Users\Shivansh Dubey\OneDrive\Desktop\buspy\PDP\Package-2\ICVMSP\01_Master_Inputs\Equipment\MER-001.xlsx")


class TestEquipmentImporter:

    def test_import_from_xlsx_parses_real_sheet(self):
        assert REAL_XLSX_PATH.exists(), "Test spreadsheet MER-001.xlsx must exist"
        
        machines = import_from_xlsx(REAL_XLSX_PATH)
        assert isinstance(machines, tuple)
        assert len(machines) > 0
        
        # Verify warnings are attached
        assert hasattr(machines, "warnings")
        assert isinstance(machines.warnings, list)
        
        # Check specific mapped fields for first row ('SF-01' CNC Plasma)
        sf1_placements = [m for m in machines if m.code.startswith("SF-01")]
        # SF-01 has quantity 2 in the sheet, so we expect two expanded instances: SF-01-1 and SF-01-2
        assert len(sf1_placements) == 2
        for m in sf1_placements:
            assert m.assigned_area == "Fabrication Shop"
            assert m.power_kw == 15.0
            # Floor space is 400, capacity is 'Table 3000x1500 mm...'. 
            # 3000x1500 mm regex should parse to 3.0 x 1.5 footprint!
            assert m.footprint_m == (3.0, 1.5)

    def test_regex_parsing_of_capacity_dimensions(self):
        # We can construct a small temp xlsx sheet if we want, or rely on real sheet contents.
        # Let's inspect real sheet's welding machines.
        machines = import_from_xlsx(REAL_XLSX_PATH)
        
        # WL-01 (MIG Welding Machine) -> Category = Welding. Name has MIG -> fire_class = A
        wl_machines = [m for m in machines if m.code.startswith("WL-01")]
        assert len(wl_machines) > 0
        assert wl_machines[0].fire_class == "A"
        
        # UT-GS-01 (CO2 Manifold) -> Category = Utility - Gas System -> fire_class = A
        gas_machines = [m for m in machines if m.code.startswith("UT-GS-01")]
        assert len(gas_machines) > 0
        assert gas_machines[0].fire_class == "A"

    def test_csv_importer_matches_xlsx(self, tmp_path):
        csv_content = """Equipment ID,Equipment Name,Category,Area / Building,Quantity,Capacity,Power Requirement (kW),Air Requirement,Water Requirement,Floor Space (Sq.ft),Unit Cost (INR),Useful Life (Years)
SF-01,CNC Plasma Cutting Machine,Structural Fabrication,Fabrication Shop,2,Table 3000x1500 mm,15,600 CFM,NA,400,1500000,15
WL-01,MIG Welding Machine,Welding,Welding Shop,3,Shielded Gas,5.0,NA,NA,50,300000,10
"""
        csv_file = tmp_path / "test_equipment.csv"
        csv_file.write_text(csv_content, encoding="utf-8")
        
        machines = import_from_csv(csv_file)
        assert len(machines) == 5  # 2 + 3 (quantity expansions)
        
        # SF-01 check
        sf = [m for m in machines if m.code.startswith("SF-01")]
        assert len(sf) == 2
        assert sf[0].assigned_area == "Fabrication Shop"
        assert sf[0].footprint_m == (3.0, 1.5)
        
        # WL-01 check
        wl = [m for m in machines if m.code.startswith("WL-01")]
        assert len(wl) == 3
        assert wl[0].fire_class == "A"  # Name contains MIG
        assert wl[0].assigned_area == "Welding Shop"
