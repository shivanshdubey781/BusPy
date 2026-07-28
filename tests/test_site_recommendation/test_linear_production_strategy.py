"""
Tests for engine/site_recommendation/linear_production_strategy.py
"""

import pytest

from engine.site_recommendation.constraint_rules import validate_layout
from engine.site_recommendation.linear_production_strategy import LinearProductionStrategy
from engine.site_recommendation.site_model import (
    MachineSpec,
    SiteBoundary,
    SiteInputSet,
)


class TestLinearProductionStrategy:

    def setup_method(self):
        self.strategy = LinearProductionStrategy()
        self.boundary = SiteBoundary(
            polygon=((0.0, 0.0), (100.0, 0.0), (100.0, 80.0), (0.0, 80.0)),
            setbacks_m={"north": 2.0, "south": 2.0, "east": 2.0, "west": 2.0},
            sub_boundaries={
                "Fabrication Shop": ((5.0, 5.0), (45.0, 5.0), (45.0, 40.0), (5.0, 40.0)),
                "Welding Shop": ((50.0, 5.0), (95.0, 5.0), (95.0, 40.0), (50.0, 40.0)),
            }
        )

    def test_places_assigned_machines_inside_respective_boundaries(self):
        m1 = MachineSpec(code="M1", footprint_m=(3.0, 2.0), power_kw=10.0, phase=3, assigned_area="Fabrication Shop")
        m2 = MachineSpec(code="M2", footprint_m=(2.0, 2.0), power_kw=5.0, phase=3, assigned_area="Welding Shop")
        
        site = SiteInputSet(boundary=self.boundary, machines=(m1, m2))
        result = self.strategy.place(site)
        
        placements = {p.machine.code: p for p in result.placements}
        p1 = placements["M1"]
        p2 = placements["M2"]
        
        # M1 should be in Fabrication Shop bounds: x in [5, 45], y in [5, 40]
        assert 5.0 <= p1.x <= 45.0
        assert 5.0 <= p1.y <= 40.0
        
        # M2 should be in Welding Shop bounds: x in [50, 95], y in [5, 40]
        assert 50.0 <= p2.x <= 95.0
        assert 5.0 <= p2.y <= 40.0


    def test_unplaced_machines_are_staged_outside_boundary_and_do_not_stack(self):
        m1 = MachineSpec(code="M1", footprint_m=(3.0, 2.0), power_kw=10.0, phase=3, assigned_area="Fabrication Shop")
        # Utility area with no defined sub_boundary
        m2 = MachineSpec(code="Substation-01", footprint_m=(5.0, 5.0), power_kw=0.0, phase=3, assigned_area="Substation")
        m3 = MachineSpec(code="PumpHouse-01", footprint_m=(4.0, 4.0), power_kw=0.0, phase=3, assigned_area="Pump House")
        
        site = SiteInputSet(boundary=self.boundary, machines=(m1, m2, m3))
        result = self.strategy.place(site)
        
        placements = {p.machine.code: p for p in result.placements}
        p2 = placements["Substation-01"]
        p3 = placements["PumpHouse-01"]
        
        # Staged coordinates must be to the left of the main boundary (x < 0)
        assert p2.x < 0.0
        assert p3.x < 0.0
        
        # Staged coordinates must not stack on top of each other
        assert p2.x != p3.x

    def test_unplaced_machines_report_unplaced_violations_but_pass_overlap_checks(self):
        m1 = MachineSpec(code="M1", footprint_m=(3.0, 2.0), power_kw=10.0, phase=3, assigned_area="Fabrication Shop")
        # Two staged machines
        m2 = MachineSpec(code="Substation-01", footprint_m=(5.0, 5.0), power_kw=0.0, phase=3, assigned_area="Substation")
        m3 = MachineSpec(code="PumpHouse-01", footprint_m=(4.0, 4.0), power_kw=0.0, phase=3, assigned_area="Pump House")
        
        site = SiteInputSet(boundary=self.boundary, machines=(m1, m2, m3))
        result = self.strategy.place(site)
        
        report = validate_layout(result)
        assert report.passed is False
        
        # Verify we got UNPLACED violations
        violations = {v.rule: v for v in report.violations}
        assert "UNPLACED" in violations
        assert violations["UNPLACED"].machine_code in {"Substation-01", "PumpHouse-01"}
        
        # Overlap violations should be empty since staged machines are excluded from pairwise checks
        assert not any(v.rule == "NO_OVERLAP" for v in report.violations)
