"""
Integration tests for engine/site_recommendation/site_recommendation_engine.py

Runs the full pipeline end-to-end with no API keys configured.
The advisor falls back to deterministic zones automatically.
"""

import pytest

from engine.site_recommendation.ai_zone_advisor import AIZoneAdvisor
from engine.site_recommendation.config import AIProviderConfig
from engine.site_recommendation.constraint_aware_strategy import ConstraintAwareStrategy
from engine.site_recommendation.site_model import (
    ConstraintReport,
    FactoryScoreSummary,
    MachineSpec,
    PlacementResult,
    SiteBoundary,
    SiteInputSet,
    SiteRecommendationResult,
)
from engine.site_recommendation.site_recommendation_engine import SiteRecommendationEngine


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_no_key_config() -> AIProviderConfig:
    return AIProviderConfig(
        provider="none",
        api_key="",
        model="",
        timeout_sec=5.0,
        max_retries=1,
        enabled=True,
    )


def make_standard_site() -> SiteInputSet:
    boundary = SiteBoundary(
        polygon=(
            (0.0, 0.0), (60.0, 0.0), (60.0, 50.0), (0.0, 50.0)
        ),
        setbacks_m={"north": 2.0, "south": 2.0, "east": 2.0, "west": 2.0},
        utilities={"power_phase": 3, "water_pressure_bar": 4.5},
    )
    machines = (
        MachineSpec(code="CNC-01", footprint_m=(4.0, 3.0), power_kw=75.0, phase=3),
        MachineSpec(code="CNC-02", footprint_m=(4.0, 3.0), power_kw=80.0, phase=3),
        MachineSpec(code="DRILL-01", footprint_m=(1.5, 1.0), power_kw=5.0, phase=1),
        MachineSpec(code="WELD-01", footprint_m=(2.0, 2.0), power_kw=30.0, phase=3,
                    fire_class="B"),
        MachineSpec(code="CONV-01", footprint_m=(5.0, 1.0), power_kw=2.0, phase=1),
    )
    return SiteInputSet(boundary=boundary, machines=machines)


def build_engine() -> SiteRecommendationEngine:
    config = make_no_key_config()
    advisor = AIZoneAdvisor(provider="none", config=config)
    strategy = ConstraintAwareStrategy()
    return SiteRecommendationEngine(advisor=advisor, strategy=strategy)


# ---------------------------------------------------------------------------
# Core integration tests
# ---------------------------------------------------------------------------

class TestSiteRecommendationEngineIntegration:

    def test_generate_returns_site_recommendation_result(self):
        engine = build_engine()
        site = make_standard_site()
        result = engine.generate(site)
        assert isinstance(result, SiteRecommendationResult)

    def test_placement_result_contains_all_machines(self):
        engine = build_engine()
        site = make_standard_site()
        result = engine.generate(site)
        placed_codes = {pm.machine.code for pm in result.placement_result.placements}
        input_codes = {m.code for m in site.machines}
        assert placed_codes == input_codes

    def test_constraint_report_is_constraint_report_instance(self):
        engine = build_engine()
        site = make_standard_site()
        result = engine.generate(site)
        assert isinstance(result.constraint_report, ConstraintReport)

    def test_score_summary_is_factory_score_summary_instance(self):
        engine = build_engine()
        site = make_standard_site()
        result = engine.generate(site)
        assert isinstance(result.score_summary, FactoryScoreSummary)

    def test_factory_score_is_in_valid_range(self):
        engine = build_engine()
        site = make_standard_site()
        result = engine.generate(site)
        assert 0.0 <= result.score_summary.factory_score <= 100.0

    def test_factory_readiness_is_known_tier(self):
        engine = build_engine()
        site = make_standard_site()
        result = engine.generate(site)
        valid_tiers = {"READY", "GOOD", "IMPROVEMENT REQUIRED", "NOT READY"}
        assert result.score_summary.factory_readiness in valid_tiers

    def test_zones_used_is_a_tuple_of_zone_suggestions(self):
        from engine.site_recommendation.site_model import ZoneSuggestion
        engine = build_engine()
        site = make_standard_site()
        result = engine.generate(site)
        assert isinstance(result.zones_used, tuple)
        for z in result.zones_used:
            assert isinstance(z, ZoneSuggestion)

    def test_ai_provider_used_is_fallback_when_no_key(self):
        engine = build_engine()
        site = make_standard_site()
        result = engine.generate(site)
        assert result.ai_provider_used == "fallback"

    def test_generate_never_raises_on_valid_input(self):
        engine = build_engine()
        site = make_standard_site()
        # If this raises the test fails; we just need it not to
        result = engine.generate(site)
        assert result is not None

    def test_generate_never_raises_on_minimal_input(self):
        engine = build_engine()
        boundary = SiteBoundary(
            polygon=((0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)),
            setbacks_m={},
        )
        machines = (
            MachineSpec(code="M-01", footprint_m=(2.0, 2.0), power_kw=5.0, phase=1),
        )
        site = SiteInputSet(boundary=boundary, machines=machines)
        result = engine.generate(site)
        assert result is not None
        assert len(result.placement_result.placements) == 1

    def test_generate_handles_single_machine(self):
        engine = build_engine()
        boundary = SiteBoundary(
            polygon=((0.0, 0.0), (20.0, 0.0), (20.0, 20.0), (0.0, 20.0)),
            setbacks_m={"north": 1.0, "south": 1.0, "east": 1.0, "west": 1.0},
        )
        machines = (
            MachineSpec(code="SOLO-01", footprint_m=(3.0, 3.0), power_kw=20.0, phase=3),
        )
        site = SiteInputSet(boundary=boundary, machines=machines)
        result = engine.generate(site)
        assert len(result.placement_result.placements) == 1
        assert result.placement_result.placements[0].machine.code == "SOLO-01"

    def test_pipeline_result_is_self_consistent(self):
        """Verify that the placement_result inside the overall result has correct site ref."""
        engine = build_engine()
        site = make_standard_site()
        result = engine.generate(site)
        # The site stored in PlacementResult must equal the input site
        assert result.placement_result.site == site

    def test_generate_linear_production_mode(self):
        engine = build_engine()
        boundary = SiteBoundary(
            polygon=((0.0, 0.0), (100.0, 0.0), (100.0, 80.0), (0.0, 80.0)),
            setbacks_m={"north": 2.0, "south": 2.0, "east": 2.0, "west": 2.0},
            sub_boundaries={
                "Fabrication Shop": ((5.0, 5.0), (45.0, 5.0), (45.0, 40.0), (5.0, 40.0))
            }
        )
        machines = (
            MachineSpec(code="M-01", footprint_m=(2.0, 2.0), power_kw=5.0, phase=3, assigned_area="Fabrication Shop"),
            MachineSpec(code="M-02", footprint_m=(2.0, 2.0), power_kw=5.0, phase=3, assigned_area="Welding Shop"), # unplaced
        )
        site = SiteInputSet(boundary=boundary, machines=machines)
        result = engine.generate(site, placement_mode="linear_production")
        
        # Verify result structures
        assert result.placement_result.site == site
        assert len(result.placement_result.placements) == 2
        
        # Check coordinates
        placements = {p.machine.code: p for p in result.placement_result.placements}
        p1 = placements["M-01"]
        p2 = placements["M-02"]
        
        # M-01 inside Fabrication Shop
        assert 5.0 <= p1.x <= 45.0
        # M-02 staged outside (x < 0)
        assert p2.x < 0.0
        
        # Verify unplaced warning shows up in constraint report
        assert result.constraint_report.passed is False
        assert any(v.rule == "UNPLACED" and v.machine_code == "M-02" for v in result.constraint_report.violations)

