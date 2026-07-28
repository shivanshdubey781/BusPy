"""
Tests for engine/site_recommendation/ai_zone_advisor.py

Verifies that the fallback path always produces valid zones
even when no API keys are set in the environment.
All tests operate with no network calls.
"""

import os
import pytest

from engine.site_recommendation.config import AIProviderConfig, get_ai_provider_config
from engine.site_recommendation.ai_zone_advisor import AIZoneAdvisor
from engine.site_recommendation.site_model import (
    MachineSpec,
    SiteBoundary,
    SiteInputSet,
    ZoneSuggestion,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def make_config_no_keys() -> AIProviderConfig:
    """Return a config with no API key — forces fallback path."""
    return AIProviderConfig(
        provider="none",
        api_key="",
        model="",
        timeout_sec=5.0,
        max_retries=1,
        enabled=True,
    )


def make_site(
    width: float = 50.0,
    height: float = 40.0,
    machines: tuple[MachineSpec, ...] = (),
) -> SiteInputSet:
    boundary = SiteBoundary(
        polygon=((0.0, 0.0), (width, 0.0), (width, height), (0.0, height)),
        setbacks_m={"north": 2.0, "south": 2.0, "east": 2.0, "west": 2.0},
    )
    return SiteInputSet(boundary=boundary, machines=machines)


def make_machines() -> tuple[MachineSpec, ...]:
    return (
        MachineSpec(code="CNC-01", footprint_m=(3.0, 2.0), power_kw=75.0, phase=3),  # heavy
        MachineSpec(code="DRILL-01", footprint_m=(1.5, 1.0), power_kw=5.0, phase=1),  # light
        MachineSpec(code="WELD-01", footprint_m=(2.0, 2.0), power_kw=30.0, phase=3,
                    fire_class="B"),  # fire-classed
    )


# ---------------------------------------------------------------------------
# _fallback_zones — core guarantee tests
# ---------------------------------------------------------------------------

class TestFallbackZones:

    def setup_method(self):
        self.config = make_config_no_keys()
        self.advisor = AIZoneAdvisor(provider="none", config=self.config)

    def test_fallback_returns_at_least_one_zone(self):
        site = make_site(machines=make_machines())
        zones = self.advisor._fallback_zones(site)
        assert len(zones) >= 1

    def test_all_returned_items_are_zone_suggestions(self):
        site = make_site(machines=make_machines())
        zones = self.advisor._fallback_zones(site)
        for z in zones:
            assert isinstance(z, ZoneSuggestion)

    def test_each_zone_has_at_least_three_polygon_vertices(self):
        site = make_site(machines=make_machines())
        zones = self.advisor._fallback_zones(site)
        for z in zones:
            assert len(z.polygon) >= 3, (
                f"Zone {z.zone_id!r} polygon has fewer than 3 vertices"
            )

    def test_fire_class_machines_get_dedicated_zone(self):
        site = make_site(machines=make_machines())
        zones = self.advisor._fallback_zones(site)
        fire_zone_ids = [z.zone_id for z in zones if z.zone_id == "ZF"]
        assert len(fire_zone_ids) >= 1, (
            "Expected a dedicated fire zone (ZF) for fire-classed machines"
        )

    def test_heavy_machines_get_dedicated_zone(self):
        site = make_site(machines=make_machines())
        zones = self.advisor._fallback_zones(site)
        heavy_zone_ids = [z.zone_id for z in zones if z.zone_id == "ZH"]
        assert len(heavy_zone_ids) >= 1

    def test_zone_polygons_inside_boundary_bounding_box(self):
        site = make_site(width=50.0, height=40.0, machines=make_machines())
        min_x, min_y, max_x, max_y = site.boundary.bounding_box()
        zones = self.advisor._fallback_zones(site)
        for z in zones:
            for (px, py) in z.polygon:
                assert min_x - 0.1 <= px <= max_x + 0.1, (
                    f"Zone {z.zone_id!r} vertex x={px} out of boundary"
                )
                assert min_y - 0.1 <= py <= max_y + 0.1, (
                    f"Zone {z.zone_id!r} vertex y={py} out of boundary"
                )

    def test_fallback_works_with_no_machines(self):
        site = make_site(machines=())
        zones = self.advisor._fallback_zones(site)
        # Should return a single catch-all zone
        assert len(zones) == 1
        assert zones[0].zone_id == "Z1"

    def test_fallback_works_with_only_light_machines(self):
        machines = (
            MachineSpec(code="CONV-01", footprint_m=(2.0, 1.0), power_kw=2.0, phase=1),
            MachineSpec(code="CONV-02", footprint_m=(2.0, 1.0), power_kw=3.0, phase=1),
        )
        site = make_site(machines=machines)
        zones = self.advisor._fallback_zones(site)
        assert len(zones) >= 1
        # No fire zone expected
        assert not any(z.zone_id == "ZF" for z in zones)

    def test_fallback_never_raises(self):
        """Fallback must always succeed — even with degenerate boundary."""
        boundary = SiteBoundary(
            polygon=((0.0, 0.0), (0.0, 0.0), (0.0, 0.0)),  # degenerate
            setbacks_m={"north": 50.0, "south": 50.0},  # setbacks larger than site
        )
        machines = (
            MachineSpec(code="M-01", footprint_m=(1.0, 1.0), power_kw=5.0, phase=1),
        )
        site = SiteInputSet(boundary=boundary, machines=machines)
        # Must not raise any exception
        zones = self.advisor._fallback_zones(site)
        assert isinstance(zones, tuple)


# ---------------------------------------------------------------------------
# suggest_zones — fallback engagement when no API key
# ---------------------------------------------------------------------------

class TestSuggestZonesNoApiKey:

    def test_suggest_zones_uses_fallback_when_no_key(self, monkeypatch):
        # Ensure env vars are absent
        monkeypatch.delenv("GROQ_API_KEY", raising=False)
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)

        config = make_config_no_keys()
        advisor = AIZoneAdvisor(provider="none", config=config)
        site = make_site(machines=make_machines())

        zones = advisor.suggest_zones(site)
        assert len(zones) >= 1
        for z in zones:
            assert isinstance(z, ZoneSuggestion)

    def test_suggest_zones_returns_zones_never_empty(self, monkeypatch):
        monkeypatch.delenv("GROQ_API_KEY", raising=False)
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)

        config = make_config_no_keys()
        advisor = AIZoneAdvisor(provider="none", config=config)
        site = make_site(machines=make_machines())

        zones = advisor.suggest_zones(site)
        assert len(zones) > 0


# ---------------------------------------------------------------------------
# get_ai_provider_config — env var reading
# ---------------------------------------------------------------------------

class TestGetAiProviderConfig:

    def test_no_keys_yields_none_provider(self, monkeypatch):
        monkeypatch.delenv("GROQ_API_KEY", raising=False)
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
        config = get_ai_provider_config()
        assert config.provider == "none"
        assert config.api_key == ""

    def test_groq_key_present_yields_groq_provider(self, monkeypatch):
        monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
        config = get_ai_provider_config()
        assert config.provider == "groq"
        assert config.api_key == "test-groq-key"

    def test_gemini_key_present_yields_gemini_provider(self, monkeypatch):
        monkeypatch.delenv("GROQ_API_KEY", raising=False)
        monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
        config = get_ai_provider_config()
        assert config.provider == "gemini"
        assert config.api_key == "test-gemini-key"

    def test_groq_key_takes_precedence_over_gemini(self, monkeypatch):
        monkeypatch.setenv("GROQ_API_KEY", "groq-key")
        monkeypatch.setenv("GEMINI_API_KEY", "gemini-key")
        config = get_ai_provider_config()
        assert config.provider == "groq"

    def test_feature_disabled_via_env(self, monkeypatch):
        monkeypatch.setenv("SITE_RECOMMENDATION_ENABLED", "false")
        config = get_ai_provider_config()
        assert config.enabled is False

    def test_feature_enabled_by_default(self, monkeypatch):
        monkeypatch.delenv("SITE_RECOMMENDATION_ENABLED", raising=False)
        config = get_ai_provider_config()
        assert config.enabled is True

    def test_config_never_raises(self, monkeypatch):
        monkeypatch.setenv("SITE_AI_TIMEOUT_SEC", "not-a-number")
        monkeypatch.setenv("SITE_AI_MAX_RETRIES", "also-not-a-number")
        config = get_ai_provider_config()
        # Should fall back to defaults without raising
        assert config.timeout_sec == 15.0
        assert config.max_retries == 2


# ---------------------------------------------------------------------------
# _parse_response — malformed input handling
# ---------------------------------------------------------------------------

class TestParseResponse:

    def setup_method(self):
        self.advisor = AIZoneAdvisor(
            provider="none",
            config=make_config_no_keys(),
        )

    def test_valid_json_array_parsed_correctly(self):
        raw = """[
            {
                "zone_id": "Z1",
                "label": "Heavy Zone",
                "polygon": [[0, 0], [10, 0], [10, 10], [0, 10]],
                "allowed_machine_codes": ["CNC-01"]
            }
        ]"""
        zones = self.advisor._parse_response(raw)
        assert len(zones) == 1
        assert zones[0].zone_id == "Z1"
        assert zones[0].label == "Heavy Zone"
        assert len(zones[0].polygon) == 4

    def test_malformed_json_returns_empty(self):
        zones = self.advisor._parse_response("this is not json {{")
        assert zones == ()

    def test_json_object_instead_of_array_returns_empty(self):
        zones = self.advisor._parse_response('{"zone_id": "Z1"}')
        assert zones == ()

    def test_empty_string_returns_empty(self):
        zones = self.advisor._parse_response("")
        assert zones == ()

    def test_code_fenced_json_is_stripped_and_parsed(self):
        raw = "```json\n[{\"zone_id\":\"Z2\",\"label\":\"L\",\"polygon\":[[0,0],[1,0],[1,1]],\"allowed_machine_codes\":[]}]\n```"
        zones = self.advisor._parse_response(raw)
        assert len(zones) == 1
        assert zones[0].zone_id == "Z2"
