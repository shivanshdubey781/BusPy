"""
Tests for engine/site_recommendation/constraint_rules.py

All tests are purely in-memory — no I/O, no network calls.
"""

import pytest

from engine.site_recommendation.constraint_rules import (
    _ELECTRICAL_CLEARANCE_M,
    _FIRE_SEPARATION_M,
    _HIGH_VOLTAGE_THRESHOLD_KW,
    check_electrical_clearance,
    check_fire_separation,
    check_no_overlap,
    check_setback,
    validate_layout,
)
from engine.site_recommendation.site_model import (
    ConstraintReport,
    MachineSpec,
    PlacedMachine,
    PlacementResult,
    SiteBoundary,
    SiteInputSet,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def make_boundary(
    width: float = 100.0,
    height: float = 80.0,
    setback: float = 2.0,
) -> SiteBoundary:
    """Rectangular boundary starting at origin."""
    return SiteBoundary(
        polygon=((0.0, 0.0), (width, 0.0), (width, height), (0.0, height)),
        setbacks_m={"north": setback, "south": setback, "east": setback, "west": setback},
    )


def make_machine(
    code: str = "M-01",
    width: float = 3.0,
    height: float = 2.0,
    power_kw: float = 10.0,
    fire_class: str | None = None,
    clearance: float = 1.0,
) -> MachineSpec:
    return MachineSpec(
        code=code,
        footprint_m=(width, height),
        power_kw=power_kw,
        phase=3,
        fire_class=fire_class,
        clearance_service_m=clearance,
    )


def placed(
    machine: MachineSpec,
    x: float,
    y: float,
) -> PlacedMachine:
    return PlacedMachine(machine=machine, x=x, y=y)


# ---------------------------------------------------------------------------
# check_setback
# ---------------------------------------------------------------------------

class TestCheckSetback:

    def test_point_inside_setback_zone_passes(self):
        boundary = make_boundary(width=100.0, height=80.0, setback=2.0)
        # (5, 5) is well inside the setback region
        assert check_setback((5.0, 5.0), boundary) is True

    def test_point_exactly_at_setback_boundary_passes(self):
        boundary = make_boundary(width=100.0, height=80.0, setback=2.0)
        # effective_min_x = 0 + 2 = 2; point at x=2 should pass
        assert check_setback((2.0, 2.0), boundary) is True

    def test_point_violating_setback_fails(self):
        boundary = make_boundary(width=100.0, height=80.0, setback=2.0)
        # x=0.5 is inside the 2 m setback from the west edge
        assert check_setback((0.5, 5.0), boundary) is False

    def test_point_outside_boundary_fails(self):
        boundary = make_boundary(width=100.0, height=80.0, setback=0.0)
        assert check_setback((-1.0, 5.0), boundary) is False

    def test_empty_boundary_always_passes(self):
        boundary = SiteBoundary(polygon=(), setbacks_m={})
        assert check_setback((999.0, 999.0), boundary) is True

    def test_no_setbacks_defined_uses_zero(self):
        boundary = SiteBoundary(
            polygon=((0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)),
            setbacks_m={},
        )
        # With zero setback the full boundary is valid
        assert check_setback((0.0, 0.0), boundary) is True
        assert check_setback((10.0, 10.0), boundary) is True


# ---------------------------------------------------------------------------
# check_no_overlap
# ---------------------------------------------------------------------------

class TestCheckNoOverlap:

    def test_non_overlapping_machines_produce_no_violations(self):
        m1 = make_machine("M-01", width=3.0, height=2.0)
        m2 = make_machine("M-02", width=3.0, height=2.0)
        # M-01 at (0,0)→(3,2); M-02 at (5,0)→(8,2) — clearly separate
        placements = (placed(m1, 0.0, 0.0), placed(m2, 5.0, 0.0))
        assert check_no_overlap(placements) == []

    def test_adjacent_touching_machines_do_not_overlap(self):
        m1 = make_machine("M-01", width=3.0, height=2.0)
        m2 = make_machine("M-02", width=3.0, height=2.0)
        # M-02 placed exactly where M-01 ends
        placements = (placed(m1, 0.0, 0.0), placed(m2, 3.0, 0.0))
        assert check_no_overlap(placements) == []

    def test_overlapping_machines_produce_violation(self):
        m1 = make_machine("M-01", width=4.0, height=3.0)
        m2 = make_machine("M-02", width=4.0, height=3.0)
        # Both at same position — fully overlapping
        placements = (placed(m1, 0.0, 0.0), placed(m2, 0.0, 0.0))
        violations = check_no_overlap(placements)
        assert len(violations) == 1
        assert violations[0].rule == "NO_OVERLAP"
        assert "M-01" in violations[0].machine_code

    def test_partial_overlap_produces_violation(self):
        m1 = make_machine("M-01", width=4.0, height=4.0)
        m2 = make_machine("M-02", width=4.0, height=4.0)
        # M-02 starts at x=3 — overlaps 1 m with M-01
        placements = (placed(m1, 0.0, 0.0), placed(m2, 3.0, 0.0))
        violations = check_no_overlap(placements)
        assert len(violations) == 1

    def test_single_machine_produces_no_violations(self):
        m = make_machine("M-01")
        assert check_no_overlap((placed(m, 0.0, 0.0),)) == []

    def test_empty_placements_produce_no_violations(self):
        assert check_no_overlap(()) == []


# ---------------------------------------------------------------------------
# check_electrical_clearance
# ---------------------------------------------------------------------------

class TestCheckElectricalClearance:

    def test_low_voltage_machines_always_pass(self):
        # Both below threshold — should pass regardless of distance
        a = placed(make_machine("M-A", power_kw=10.0), x=0.0, y=0.0)
        b = placed(make_machine("M-B", power_kw=10.0), x=0.1, y=0.0)
        assert check_electrical_clearance(a, b) is True

    def test_one_low_one_high_voltage_passes(self):
        a = placed(make_machine("M-A", power_kw=10.0), x=0.0, y=0.0)
        b = placed(make_machine("M-B", power_kw=100.0), x=0.0, y=0.0)
        assert check_electrical_clearance(a, b) is True

    def test_two_high_voltage_machines_far_apart_pass(self):
        a = placed(make_machine("M-A", width=2.0, height=2.0, power_kw=100.0), x=0.0, y=0.0)
        b = placed(make_machine("M-B", width=2.0, height=2.0, power_kw=100.0), x=20.0, y=0.0)
        assert check_electrical_clearance(a, b) is True

    def test_two_high_voltage_machines_touching_may_fail(self):
        # Adjacent high-voltage machines — edge distance is ~0
        a = placed(make_machine("M-A", width=2.0, height=2.0, power_kw=100.0), x=0.0, y=0.0)
        b = placed(make_machine("M-B", width=2.0, height=2.0, power_kw=100.0), x=2.0, y=0.0)
        # Edge-to-edge is 0 which is < 1.0 m clearance
        assert check_electrical_clearance(a, b) is False


# ---------------------------------------------------------------------------
# check_fire_separation
# ---------------------------------------------------------------------------

class TestCheckFireSeparation:

    def test_no_fire_class_always_passes(self):
        a = placed(make_machine("M-A", fire_class=None), x=0.0, y=0.0)
        b = placed(make_machine("M-B", fire_class=None), x=0.1, y=0.0)
        assert check_fire_separation(a, b) is True

    def test_fire_class_machine_with_sufficient_separation_passes(self):
        # Place machines 30 m apart — well above 3 m fire separation
        a = placed(make_machine("M-A", width=2.0, height=2.0, fire_class="B"), x=0.0, y=0.0)
        b = placed(make_machine("M-B", width=2.0, height=2.0), x=30.0, y=0.0)
        assert check_fire_separation(a, b) is True

    def test_fire_class_machine_too_close_fails(self):
        # Adjacent machines with fire_class — edge distance ~0 < 3 m
        a = placed(make_machine("M-A", width=2.0, height=2.0, fire_class="A"), x=0.0, y=0.0)
        b = placed(make_machine("M-B", width=2.0, height=2.0), x=2.5, y=0.0)
        assert check_fire_separation(a, b) is False

    def test_both_fire_class_close_fails(self):
        a = placed(make_machine("M-A", width=2.0, height=2.0, fire_class="C"), x=0.0, y=0.0)
        b = placed(make_machine("M-B", width=2.0, height=2.0, fire_class="C"), x=2.0, y=0.0)
        assert check_fire_separation(a, b) is False


# ---------------------------------------------------------------------------
# validate_layout
# ---------------------------------------------------------------------------

class TestValidateLayout:

    def _make_result(self, placements, boundary=None):
        if boundary is None:
            boundary = make_boundary()
        machines = tuple(pm.machine for pm in placements)
        site = SiteInputSet(boundary=boundary, machines=machines)
        return PlacementResult(placements=tuple(placements), site=site)

    def test_valid_layout_passes_all_checks(self):
        m1 = make_machine("CNC-01", width=3.0, height=2.0, power_kw=10.0)
        m2 = make_machine("CNC-02", width=3.0, height=2.0, power_kw=10.0)
        placements = [placed(m1, 5.0, 5.0), placed(m2, 15.0, 5.0)]
        result = self._make_result(placements)
        report = validate_layout(result)
        assert report.passed is True
        assert len(report.violations) == 0

    def test_layout_with_overlap_fails(self):
        m1 = make_machine("CNC-01", width=5.0, height=5.0, power_kw=10.0)
        m2 = make_machine("CNC-02", width=5.0, height=5.0, power_kw=10.0)
        placements = [placed(m1, 5.0, 5.0), placed(m2, 5.0, 5.0)]  # same position
        result = self._make_result(placements)
        report = validate_layout(result)
        assert report.passed is False
        assert any(v.rule == "NO_OVERLAP" for v in report.violations)

    def test_layout_with_setback_violation_fails(self):
        m = make_machine("CNC-01", width=3.0, height=2.0, power_kw=10.0)
        boundary = make_boundary(setback=5.0)
        placements = [placed(m, 0.5, 0.5)]  # inside 5 m setback
        result = self._make_result(placements, boundary=boundary)
        report = validate_layout(result)
        assert report.passed is False
        assert any(v.rule == "SETBACK" for v in report.violations)

    def test_empty_placements_pass(self):
        site = SiteInputSet(boundary=make_boundary(), machines=())
        result = PlacementResult(placements=(), site=site)
        report = validate_layout(result)
        assert report.passed is True

    def test_constraint_report_ok_classmethod(self):
        report = ConstraintReport.ok()
        assert report.passed is True
        assert report.violations == ()
