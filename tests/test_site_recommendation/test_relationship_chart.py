"""
Tests for engine.site_recommendation.relationship_chart
"""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest

from engine.site_recommendation.relationship_chart import (
    HARD_SAFETY_OVERRIDES,
    RATING_WEIGHT,
    ClosenessRating,
    RelationshipChart,
    RelationshipEntry,
    _extract_category,
    _fallback_chart,
    _parse_chart_response,
    extract_categories,
    generate_relationship_chart,
)
from engine.site_recommendation.site_model import MachineSpec


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _make_machine(
    code: str,
    label: str = "",
    category: str = "",
    fire_class: str | None = None,
    power_kw: float = 10.0,
    heat_output: str = "normal",
) -> MachineSpec:
    return MachineSpec(
        code=code,
        footprint_m=(2.0, 2.0),
        power_kw=power_kw,
        phase=3,
        label=label,
        category=category,
        fire_class=fire_class,
        heat_output=heat_output,
    )


def _make_advisor(api_key: str = "test-key", provider: str = "groq") -> MagicMock:
    advisor = MagicMock()
    advisor._config = MagicMock()
    advisor._config.api_key = api_key
    advisor._config.max_retries = 2
    advisor._provider = provider
    return advisor


# ---------------------------------------------------------------------------
# 1. Category extraction priority
# ---------------------------------------------------------------------------

class TestExtractCategory:
    def test_uses_category_field_first(self):
        m = _make_machine("CNC-01", label="CNC Machine", category="CNC Machining")
        assert _extract_category(m) == "CNC Machining"

    def test_falls_back_to_label_when_category_empty(self):
        m = _make_machine("CNC-01", label="CNC Machine", category="")
        assert _extract_category(m) == "CNC Machine"

    def test_falls_back_to_code_prefix_last_resort(self):
        m = _make_machine("SF-01", label="", category="")
        assert _extract_category(m) == "SF"

    def test_full_code_used_when_no_prefix(self):
        m = _make_machine("MACHINE", label="", category="")
        assert _extract_category(m) == "MACHINE"


# ---------------------------------------------------------------------------
# 2. Hard safety overrides — field-based matching
# ---------------------------------------------------------------------------

class TestHardSafetyOverrides:
    """
    Critical: overrides must fire on real MachineSpec field values,
    NOT on category-string token matching.
    """

    def test_fire_class_B_machine_triggers_X_override_with_fire_class_A(self):
        """Real fire_class fields trigger the override — not string categories."""
        m_paint = _make_machine("PB-01", category="Painting Shop", fire_class="B")
        m_weld  = _make_machine("GW-01", category="Gas Welding", fire_class="A")
        chart = RelationshipChart(entries=(), overrides=HARD_SAFETY_OVERRIDES)
        weight = chart.weight_for(m_paint, m_weld)
        assert weight == RATING_WEIGHT["X"], (
            f"Expected X ({RATING_WEIGHT['X']}), got {weight}. "
            "Override must match on fire_class field, not category string."
        )

    def test_override_symmetric(self):
        """weight_for(a, b) == weight_for(b, a) for overrides."""
        m_a = _make_machine("PB-01", fire_class="B")
        m_b = _make_machine("GW-01", fire_class="A")
        chart = RelationshipChart(entries=(), overrides=HARD_SAFETY_OVERRIDES)
        assert chart.weight_for(m_a, m_b) == chart.weight_for(m_b, m_a)

    def test_fire_class_none_does_not_trigger_fire_override(self):
        """Machines without fire_class should not trigger the fire-class override."""
        m_a = _make_machine("CNC-01", fire_class=None, power_kw=10.0)
        m_b = _make_machine("LATHE-01", fire_class=None, power_kw=15.0)
        chart = RelationshipChart(entries=(), overrides=HARD_SAFETY_OVERRIDES)
        weight = chart.weight_for(m_a, m_b)
        # Should be the default U=0 since no override fires and no chart entry
        assert weight == RATING_WEIGHT["U"]

    def test_high_voltage_and_fire_class_triggers_X(self):
        """Machine with fire_class + high-power machine triggers electrical ignition X."""
        m_fire   = _make_machine("SPRAY-01", fire_class="B", power_kw=5.0)
        m_hv     = _make_machine("PRESS-01", fire_class=None, power_kw=75.0)  # > 50 kW
        chart = RelationshipChart(entries=(), overrides=HARD_SAFETY_OVERRIDES)
        weight = chart.weight_for(m_fire, m_hv)
        assert weight == RATING_WEIGHT["X"]

    def test_override_wins_over_ai_O_rating(self):
        """Even when AI says O, the hard override forces X."""
        m_paint = _make_machine("PB-01", category="Painting Shop", fire_class="B")
        m_gas   = _make_machine("GW-01", category="Welding",       fire_class="A")
        # AI/fallback entry says O for these categories
        ai_entry = RelationshipEntry(
            category_a="Painting Shop",
            category_b="Welding",
            rating=ClosenessRating.O,
            reason="AI said ordinary",
            source="ai",
        )
        chart = RelationshipChart(
            entries=(ai_entry,),
            overrides=HARD_SAFETY_OVERRIDES,
        )
        weight = chart.weight_for(m_paint, m_gas)
        assert weight == RATING_WEIGHT["X"], (
            "Hard safety override must win over AI O rating."
        )

    def test_wet_process_near_high_voltage_triggers_X(self):
        """heat_output=critical (wet/steam) next to HV panel → X."""
        m_hv      = _make_machine("TR-01", power_kw=80.0, heat_output="normal")
        m_quench  = _make_machine("QT-01", power_kw=3.0,  heat_output="critical")
        chart = RelationshipChart(entries=(), overrides=HARD_SAFETY_OVERRIDES)
        weight = chart.weight_for(m_hv, m_quench)
        assert weight == RATING_WEIGHT["X"]


# ---------------------------------------------------------------------------
# 3. Category-based chart lookup (after override check)
# ---------------------------------------------------------------------------

class TestCategoryLookup:
    def test_weight_for_resolves_by_category_for_imported_machines(self):
        m_a = _make_machine("CNC-01", category="CNC Machining")
        m_b = _make_machine("ASM-01", category="Assembly")
        entry = RelationshipEntry(
            category_a="Assembly", category_b="CNC Machining",
            rating=ClosenessRating.I,
            reason="Parts flow CNC → assembly",
            source="ai",
        )
        chart = RelationshipChart(entries=(entry,))
        weight = chart.weight_for(m_a, m_b)
        assert weight == RATING_WEIGHT["I"]

    def test_default_U_when_no_match_and_no_override(self):
        m_a = _make_machine("X-01", category="Unique Cat A")
        m_b = _make_machine("Y-01", category="Unique Cat B")
        chart = RelationshipChart(entries=())
        assert chart.weight_for(m_a, m_b) == RATING_WEIGHT["U"]


# ---------------------------------------------------------------------------
# 4. Fallback chart
# ---------------------------------------------------------------------------

class TestFallbackChart:
    def test_always_succeeds_with_empty_categories(self):
        chart = _fallback_chart(())
        assert isinstance(chart, RelationshipChart)
        assert chart.is_fallback is True

    def test_single_category_produces_no_pairs(self):
        chart = _fallback_chart(("CNC",))
        assert chart.entry_count == 0

    def test_two_categories_produce_one_pair(self):
        chart = _fallback_chart(("CNC", "Assembly"))
        assert chart.entry_count == 1

    def test_n_categories_produce_n_choose_2_pairs(self):
        cats = tuple(f"Cat{i}" for i in range(6))
        chart = _fallback_chart(cats)
        expected = 6 * 5 // 2
        assert chart.entry_count == expected

    def test_paint_weld_fallback_is_X(self):
        cats = ("Painting Shop", "Welding")
        chart = _fallback_chart(cats)
        # The keyword match for paint+weld should give X
        entries = chart.all_entries()
        assert len(entries) == 1
        assert entries[0].rating == ClosenessRating.X

    def test_has_category_returns_true_for_included_category(self):
        chart = _fallback_chart(("CNC", "Assembly"))
        assert chart.has_category("CNC")
        assert chart.has_category("Assembly")

    def test_has_category_returns_false_for_absent_category(self):
        chart = _fallback_chart(("CNC", "Assembly"))
        assert not chart.has_category("Painting Shop")


# ---------------------------------------------------------------------------
# 5. AI response parsing
# ---------------------------------------------------------------------------

class TestParseChartResponse:
    def test_valid_response_parsed_correctly(self):
        payload = json.dumps([
            {"category_a": "CNC", "category_b": "Assembly", "rating": "I", "reason": "test"},
            {"category_a": "Paint", "category_b": "Welding", "rating": "X", "reason": "hazard"},
        ])
        categories = ("CNC", "Assembly", "Paint", "Welding")
        chart = _parse_chart_response(payload, categories)
        assert chart is not None
        assert chart.entry_count == 2
        assert chart.is_fallback is False

    def test_code_fences_stripped(self):
        payload = "```json\n[{\"category_a\":\"A\",\"category_b\":\"B\",\"rating\":\"O\",\"reason\":\"test\"}]\n```"
        chart = _parse_chart_response(payload, ("A", "B"))
        assert chart is not None
        assert chart.entry_count == 1

    def test_invalid_json_returns_none(self):
        assert _parse_chart_response("not json", ("A", "B")) is None

    def test_empty_array_returns_none(self):
        assert _parse_chart_response("[]", ("A", "B")) is None

    def test_non_array_returns_none(self):
        assert _parse_chart_response("{}", ("A", "B")) is None

    def test_unknown_rating_defaults_to_U(self):
        payload = json.dumps([
            {"category_a": "A", "category_b": "B", "rating": "Z", "reason": "bad"}
        ])
        chart = _parse_chart_response(payload, ("A", "B"))
        assert chart is not None
        assert chart.all_entries()[0].rating == ClosenessRating.U


# ---------------------------------------------------------------------------
# 6. Large payload tests (190-pair realistic scenarios)
# ---------------------------------------------------------------------------

class TestLargePayload:
    def _build_190_pair_payload(self, categories: tuple[str, ...]) -> str:
        import itertools
        pairs = [
            {"category_a": a, "category_b": b, "rating": "O", "reason": "test"}
            for a, b in itertools.combinations(sorted(categories), 2)
        ]
        return json.dumps(pairs)

    def test_valid_190_pairs_parsed_correctly(self):
        categories = tuple(f"Category_{i}" for i in range(20))
        payload = self._build_190_pair_payload(categories)
        chart = _parse_chart_response(payload, categories)
        assert chart is not None
        assert not chart.is_fallback
        assert chart.entry_count == 190

    def test_mid_stream_truncated_payload_returns_none(self):
        """Truncated JSON at 30% through a 190-pair payload must not crash, returns None."""
        categories = tuple(f"Category_{i}" for i in range(20))
        full_payload = self._build_190_pair_payload(categories)
        truncated = full_payload[: len(full_payload) // 3]
        result = _parse_chart_response(truncated, categories)
        assert result is None  # parse fails gracefully

    def test_generate_relationship_chart_falls_back_on_truncated_response(self):
        """generate_relationship_chart() must return fallback chart on all AI failures."""
        categories = tuple(f"Category_{i}" for i in range(20))
        advisor = _make_advisor(api_key="test-key", provider="groq")

        import itertools
        full_payload = json.dumps([
            {"category_a": a, "category_b": b, "rating": "O", "reason": "test"}
            for a, b in itertools.combinations(sorted(categories), 2)
        ])
        truncated = full_payload[: len(full_payload) // 3]
        advisor._call_provider.return_value = truncated

        chart = generate_relationship_chart(categories=categories, advisor=advisor)
        # Must fall back — never crash, must cover all categories
        assert chart is not None
        assert chart.is_fallback is True
        for cat in categories:
            assert chart.has_category(cat), f"Fallback chart missing category: {cat}"

    def test_generate_relationship_chart_with_valid_large_response(self):
        """Full valid 190-pair response from AI must be used (not fallback)."""
        categories = tuple(f"Category_{i}" for i in range(20))
        advisor = _make_advisor(api_key="test-key", provider="groq")

        import itertools
        full_payload = json.dumps([
            {"category_a": a, "category_b": b, "rating": "I", "reason": "test"}
            for a, b in itertools.combinations(sorted(categories), 2)
        ])
        advisor._call_provider.return_value = full_payload

        chart = generate_relationship_chart(categories=categories, advisor=advisor)
        assert chart is not None
        assert not chart.is_fallback
        assert chart.entry_count == 190


# ---------------------------------------------------------------------------
# 7. extract_categories helper
# ---------------------------------------------------------------------------

class TestExtractCategories:
    def test_deduplicates_categories(self):
        machines = (
            _make_machine("CNC-01", category="CNC"),
            _make_machine("CNC-02", category="CNC"),
            _make_machine("ASM-01", category="Assembly"),
        )
        cats = extract_categories(machines)
        assert cats == ("Assembly", "CNC")  # sorted, deduplicated

    def test_empty_tuple_returns_empty(self):
        assert extract_categories(()) == ()
