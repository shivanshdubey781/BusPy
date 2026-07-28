"""
Tests for engine/site_recommendation/constraint_aware_strategy.py
"""

import pytest

from engine.site_recommendation.constraint_aware_strategy import ConstraintAwareStrategy
from engine.site_recommendation.site_model import (
    MachineSpec,
    PlacedMachine,
    PlacementResult,
    SiteBoundary,
    SiteInputSet,
    ZoneSuggestion,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def make_boundary(width: float = 50.0, height: float = 40.0) -> SiteBoundary:
    return SiteBoundary(
        polygon=((0.0, 0.0), (width, 0.0), (width, height), (0.0, height)),
        setbacks_m={"north": 1.0, "south": 1.0, "east": 1.0, "west": 1.0},
    )


def make_machine(code: str, width: float = 3.0, height: float = 2.0,
                 power_kw: float = 10.0) -> MachineSpec:
    return MachineSpec(
        code=code,
        footprint_m=(width, height),
        power_kw=power_kw,
        phase=3,
        clearance_service_m=1.0,
    )


def make_zone(
    zone_id: str,
    label: str,
    x0: float = 0.0, y0: float = 0.0,
    x1: float = 25.0, y1: float = 40.0,
    codes: tuple[str, ...] = (),
) -> ZoneSuggestion:
    return ZoneSuggestion(
        zone_id=zone_id,
        label=label,
        polygon=((x0, y0), (x1, y0), (x1, y1), (x0, y1)),
        allowed_machine_codes=codes,
    )


# ---------------------------------------------------------------------------
# ConstraintAwareStrategy.execute (no-op adapter)
# ---------------------------------------------------------------------------

class TestExecuteAdapter:

    def test_execute_does_not_raise(self):
        strategy = ConstraintAwareStrategy()
        # Should silently succeed with no return value
        result = strategy.execute(project=None, rule=None)
        assert result is None


# ---------------------------------------------------------------------------
# ConstraintAwareStrategy.place
# ---------------------------------------------------------------------------

class TestPlace:

    def setup_method(self):
        self.strategy = ConstraintAwareStrategy()
        self.boundary = make_boundary()

    def _make_site(self, machines: tuple[MachineSpec, ...]) -> SiteInputSet:
        return SiteInputSet(boundary=self.boundary, machines=machines)

    def test_returns_placement_result(self):
        machines = (make_machine("M-01"), make_machine("M-02"))
        site = self._make_site(machines)
        zones = (make_zone("Z1", "All Machines"),)
        result = self.strategy.place(site, zones)
        assert isinstance(result, PlacementResult)

    def test_all_machines_are_placed(self):
        machines = (
            make_machine("M-01"),
            make_machine("M-02"),
            make_machine("M-03"),
        )
        site = self._make_site(machines)
        zones = (make_zone("Z1", "All Machines"),)
        result = self.strategy.place(site, zones)
        placed_codes = {pm.machine.code for pm in result.placements}
        assert placed_codes == {"M-01", "M-02", "M-03"}

    def test_placed_machine_count_matches_input(self):
        machines = tuple(make_machine(f"M-{i:02d}") for i in range(5))
        site = self._make_site(machines)
        zones = (make_zone("Z1", "All Machines"),)
        result = self.strategy.place(site, zones)
        assert len(result.placements) == 5

    def test_machines_assigned_to_correct_zones_by_code(self):
        m_heavy = make_machine("HEAVY-01", power_kw=100.0)
        m_light = make_machine("LIGHT-01", power_kw=5.0)
        site = self._make_site((m_heavy, m_light))

        zones = (
            make_zone("ZH", "Heavy", x0=0.0, x1=25.0, codes=("HEAVY-01",)),
            make_zone("ZL", "Light", x0=25.0, x1=50.0, codes=("LIGHT-01",)),
        )
        result = self.strategy.place(site, zones)

        placements_by_code = {pm.machine.code: pm for pm in result.placements}
        # HEAVY-01 should be inside ZH x=[0,25]
        heavy_pm = placements_by_code["HEAVY-01"]
        assert 0.0 <= heavy_pm.x < 25.0

        # LIGHT-01 should be inside ZL x=[25,50]
        light_pm = placements_by_code["LIGHT-01"]
        assert 25.0 <= light_pm.x <= 50.0

    def test_open_zone_accepts_any_machine(self):
        machines = (make_machine("M-01"), make_machine("M-02"))
        site = self._make_site(machines)
        # Zone with empty allowed_machine_codes → open zone
        zones = (make_zone("Z-OPEN", "Open Zone", codes=()),)
        result = self.strategy.place(site, zones)
        assert len(result.placements) == 2

    def test_empty_zones_tuple_falls_back_to_default_zone(self):
        machines = (make_machine("M-01"),)
        site = self._make_site(machines)
        result = self.strategy.place(site, zones=())
        assert len(result.placements) == 1

    def test_placed_machines_have_numeric_coordinates(self):
        machines = (make_machine("M-01"),)
        site = self._make_site(machines)
        zones = (make_zone("Z1", "All Machines"),)
        result = self.strategy.place(site, zones)
        for pm in result.placements:
            assert isinstance(pm.x, float)
            assert isinstance(pm.y, float)

    def test_result_preserves_site_reference(self):
        machines = (make_machine("M-01"),)
        site = self._make_site(machines)
        zones = (make_zone("Z1", "All Machines"),)
        result = self.strategy.place(site, zones)
        assert result.site is site

    def test_multiple_machines_in_same_zone_do_not_all_stack_at_origin(self):
        machines = tuple(make_machine(f"M-{i:02d}") for i in range(4))
        site = self._make_site(machines)
        zones = (make_zone("Z1", "All Machines", x0=0.0, x1=50.0, y0=0.0, y1=40.0),)
        result = self.strategy.place(site, zones)
        # Positions should not all be identical — cursor should advance
        positions = [(pm.x, pm.y) for pm in result.placements]
        # At least two distinct positions expected
        assert len(set(positions)) >= 2
