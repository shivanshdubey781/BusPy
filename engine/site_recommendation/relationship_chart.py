"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — SLP Relationship Chart

Description:
Implements the Systematic Layout Planning (SLP) closeness
relationship chart.  AI rates category pairs; hard safety
overrides based on MachineSpec field values always take
precedence.  Falls back to a deterministic common-sense
table on any AI failure.

Version:
0.8.0-beta add-on v4
-------------------------------------------------------
"""

from __future__ import annotations

import itertools
import json
import logging
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Any, Literal

if TYPE_CHECKING:
    from engine.site_recommendation.ai_zone_advisor import AIZoneAdvisor

from engine.site_recommendation.site_model import MachineSpec

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Closeness rating enum + weights
# ---------------------------------------------------------------------------

class ClosenessRating(str, Enum):
    A = "A"  # Absolutely necessary adjacent
    E = "E"  # Especially important
    I = "I"  # Important
    O = "O"  # Ordinary closeness okay
    U = "U"  # Unimportant
    X = "X"  # Must be kept apart (safety/hazard)


RATING_WEIGHT: dict[str, int] = {
    "A":  6,
    "E":  4,
    "I":  2,
    "O":  1,
    "U":  0,
    "X": -8,
}

_HIGH_VOLTAGE_THRESHOLD_KW: float = 50.0


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RelationshipEntry:
    """A single rated pair in the SLP chart."""

    category_a: str
    category_b: str
    rating: ClosenessRating
    reason: str
    source: Literal["ai", "rule"]


@dataclass(frozen=True)
class SafetyOverride:
    """Field-based safety rule — matches on MachineSpec attribute values.

    attr_a / attr_b are MachineSpec attribute names or virtual computed
    keys (see _resolve_attr).  val_a / val_b are the required values;
    None means "any non-None value".  The pair is matched symmetrically.
    """

    attr_a: str
    val_a: str | bool | None        # None = any truthy value
    attr_b: str
    val_b: str | bool | None
    rating: ClosenessRating
    reason: str


# ---------------------------------------------------------------------------
# Hard safety overrides (non-negotiable, never overridden by AI)
# ---------------------------------------------------------------------------

HARD_SAFETY_OVERRIDES: tuple[SafetyOverride, ...] = (
    # Incompatible fire hazard classes must be separated
    SafetyOverride(
        "fire_class", "A", "fire_class", "B",
        ClosenessRating.X, "Incompatible fire hazard classes A and B",
    ),
    # Any fire-classed machine next to high-voltage (>50 kW) equipment
    SafetyOverride(
        "fire_class", None, "high_voltage", True,
        ClosenessRating.X, "Fire hazard + electrical ignition source",
    ),
    # Two distinct fire-class machines of same class still need fire-ext nearby
    # (handled by fire extinguisher attraction below, not an X between same-class)

    # High-voltage panel must not be near water sources (heat output "critical"
    # is used as a proxy for wet processes such as quench tanks)
    SafetyOverride(
        "high_voltage", True, "heat_output", "critical",
        ClosenessRating.X, "Electrical safety — no wet/steam process near HV panel",
    ),
)


def _resolve_attr(machine: MachineSpec, attr: str) -> Any:
    """Resolve a real or virtual MachineSpec attribute.

    Virtual attributes:
        high_voltage  → bool: machine.power_kw > _HIGH_VOLTAGE_THRESHOLD_KW
    """
    if attr == "high_voltage":
        return machine.power_kw > _HIGH_VOLTAGE_THRESHOLD_KW
    return getattr(machine, attr, None)


def _override_matches(override: SafetyOverride, m_a: MachineSpec, m_b: MachineSpec) -> bool:
    """Check if the override fires for (m_a, m_b) or (m_b, m_a) — symmetric."""
    def _side(ma: MachineSpec, mb: MachineSpec) -> bool:
        va = _resolve_attr(ma, override.attr_a)
        vb = _resolve_attr(mb, override.attr_b)
        a_matches = (override.val_a is None and va) or (va == override.val_a)
        b_matches = (override.val_b is None and vb) or (vb == override.val_b)
        return bool(a_matches and b_matches)
    return _side(m_a, m_b) or _side(m_b, m_a)


# ---------------------------------------------------------------------------
# RelationshipChart
# ---------------------------------------------------------------------------

class RelationshipChart:
    """Lookup object mapping machine pairs to SLP closeness weights.

    Resolution priority in weight_for():
    1. HARD_SAFETY_OVERRIDES — matched against MachineSpec field values
    2. AI / fallback category chart entries
    3. Default: RATING_WEIGHT["U"] = 0

    Parameters
    ----------
    entries:
        Category-pair entries (from AI or fallback).
    overrides:
        Attribute-based safety override rules; defaults to
        HARD_SAFETY_OVERRIDES.
    is_fallback:
        True when the chart was produced by _fallback_chart(), not by AI.
    """

    def __init__(
        self,
        entries: tuple[RelationshipEntry, ...],
        overrides: tuple[SafetyOverride, ...] = HARD_SAFETY_OVERRIDES,
        *,
        is_fallback: bool = False,
    ) -> None:
        self._entries = entries
        self._overrides = overrides
        self.is_fallback = is_fallback

        # Build a fast lookup dict keyed by canonical (a, b) pair
        self._lookup: dict[tuple[str, str], RelationshipEntry] = {}
        for entry in entries:
            key = _canonical_key(entry.category_a, entry.category_b)
            self._lookup[key] = entry

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def weight_for(self, machine_a: MachineSpec, machine_b: MachineSpec) -> int:
        """Return the SLP weight for a machine pair.

        Priority:
        1. Hard safety attribute overrides (never overridden by AI)
        2. Category-string match in the chart
        3. Default U = 0
        """
        # Priority 1: attribute-based hard overrides
        for override in self._overrides:
            if _override_matches(override, machine_a, machine_b):
                return RATING_WEIGHT[override.rating.value]

        # Priority 2: category lookup
        cat_a = _extract_category(machine_a)
        cat_b = _extract_category(machine_b)
        key = _canonical_key(cat_a, cat_b)
        entry = self._lookup.get(key)
        if entry is not None:
            return RATING_WEIGHT[entry.rating.value]

        # Priority 3: default unimportant
        return RATING_WEIGHT["U"]

    def all_entries(self) -> tuple[RelationshipEntry, ...]:
        """Return all category-pair entries for UI display."""
        return self._entries

    def override_as_entries(self) -> tuple[RelationshipEntry, ...]:
        """Return hard overrides as RelationshipEntry objects for UI display."""
        return tuple(
            RelationshipEntry(
                category_a=f"[{ov.attr_a}={ov.val_a}]",
                category_b=f"[{ov.attr_b}={ov.val_b}]",
                rating=ov.rating,
                reason=ov.reason,
                source="rule",
            )
            for ov in self._overrides
        )

    @property
    def entry_count(self) -> int:
        return len(self._entries)

    def has_category(self, category: str) -> bool:
        """Return True if the category appears in at least one entry."""
        return any(
            e.category_a == category or e.category_b == category
            for e in self._entries
        )


# ---------------------------------------------------------------------------
# Category extraction (priority: xlsx field → label → code-prefix)
# ---------------------------------------------------------------------------

def _extract_category(machine: MachineSpec) -> str:
    """Extract a human category string from a MachineSpec.

    Priority:
    1. machine.category — set by equipment_importer from xlsx Category column
    2. machine.label    — manually typed label
    3. code-prefix      — e.g. "CNC-01" → "CNC" (last resort)
    """
    if machine.category:
        return machine.category.strip()
    if machine.label:
        return machine.label.strip()
    # Code-prefix fallback
    prefix = re.split(r"[-_\d]", machine.code)[0].strip()
    return prefix or machine.code


def _canonical_key(a: str, b: str) -> tuple[str, str]:
    """Return a canonical sorted pair for dict lookup."""
    return (a, b) if a <= b else (b, a)


# ---------------------------------------------------------------------------
# AI-driven chart generation
# ---------------------------------------------------------------------------

def generate_relationship_chart(
    categories: tuple[str, ...],
    advisor: AIZoneAdvisor,
) -> RelationshipChart:
    """Generate an SLP relationship chart for the given categories.

    Attempts to call the AI advisor.  On any failure (missing key,
    timeout, bad JSON, truncated payload) falls back to
    _fallback_chart() which always succeeds.

    Hard safety overrides are applied AFTER the AI/fallback pass and
    always win for the same pair.

    Parameters
    ----------
    categories:
        Distinct machine categories to rate (e.g. ("CNC", "Paint Booth")).
    advisor:
        AIZoneAdvisor instance used to call the AI provider.

    Returns
    -------
    RelationshipChart
        Always a valid chart object; never raises.
    """
    if not categories or len(categories) < 2:
        return _fallback_chart(categories)

    if not advisor._config.api_key or advisor._provider == "none":
        logger.info("RelationshipChart: no AI key configured — using fallback chart.")
        return _fallback_chart(categories)

    # Build the prompt
    pairs = list(itertools.combinations(sorted(categories), 2))
    prompt = _build_relationship_prompt(pairs)

    # Call AI with the same retry pattern as AIZoneAdvisor
    for attempt in range(max(1, advisor._config.max_retries)):
        try:
            raw = advisor._call_provider(prompt)
            chart = _parse_chart_response(raw, categories)
            if chart is not None:
                logger.info(
                    "RelationshipChart: AI returned %d entries (attempt %d).",
                    chart.entry_count,
                    attempt + 1,
                )
                return chart
            logger.warning(
                "RelationshipChart: AI response parsed empty on attempt %d.", attempt + 1
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "RelationshipChart: AI call failed on attempt %d: %s", attempt + 1, exc
            )

    logger.warning("RelationshipChart: all attempts failed — using fallback chart.")
    return _fallback_chart(categories)


def _build_relationship_prompt(pairs: list[tuple[str, str]]) -> str:
    """Build the AI prompt asking for SLP closeness ratings for all pairs."""
    pairs_json = json.dumps([[a, b] for a, b in pairs], indent=2)
    return (
        "You are an industrial facility layout expert applying Systematic Layout Planning (SLP).\n"
        "Rate the closeness relationship for each pair of equipment categories listed below.\n\n"
        "Use these closeness ratings:\n"
        "  A = Absolutely necessary adjacent (workflow dependency, shared tool, safety access)\n"
        "  E = Especially important (frequent material transfer, shared operator)\n"
        "  I = Important (occasional transfer, coordination needed)\n"
        "  O = Ordinary closeness acceptable\n"
        "  U = Unimportant (no relationship)\n"
        "  X = Must be KEPT APART (fire hazard, incompatible processes, safety code)\n\n"
        "Respond with ONLY a JSON array.  Each element must have exactly these keys:\n"
        "  category_a: string (from the input pair, first element)\n"
        "  category_b: string (from the input pair, second element)\n"
        "  rating:     one of A E I O U X\n"
        "  reason:     one concise sentence explaining the rating\n\n"
        "Do not include markdown code fences.  Do not add extra keys.\n\n"
        f"Equipment category pairs to rate:\n{pairs_json}"
    )


def _parse_chart_response(
    raw: str, categories: tuple[str, ...]
) -> RelationshipChart | None:
    """Parse AI JSON response into a RelationshipChart.

    Returns None on any parse failure so the caller can fall back.
    Handles code fences and truncated responses gracefully.
    """
    try:
        text = raw.strip()
        if text.startswith("```"):
            lines = text.splitlines()
            text = "\n".join(
                line for line in lines
                if not line.strip().startswith("```")
            )

        data = json.loads(text)
        if not isinstance(data, list):
            logger.warning("RelationshipChart: AI response is not a JSON array.")
            return None

        entries: list[RelationshipEntry] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            rating_raw = str(item.get("rating", "U")).strip().upper()
            if rating_raw not in RATING_WEIGHT:
                rating_raw = "U"
            try:
                rating = ClosenessRating(rating_raw)
            except ValueError:
                rating = ClosenessRating.U
            entries.append(
                RelationshipEntry(
                    category_a=str(item.get("category_a", "")),
                    category_b=str(item.get("category_b", "")),
                    rating=rating,
                    reason=str(item.get("reason", "")),
                    source="ai",
                )
            )

        if not entries:
            return None

        return RelationshipChart(entries=tuple(entries), is_fallback=False)

    except Exception as exc:  # noqa: BLE001
        logger.warning("RelationshipChart: failed to parse AI response: %s", exc)
        return None


# ---------------------------------------------------------------------------
# Deterministic fallback chart (no network, always succeeds)
# ---------------------------------------------------------------------------

# Common-sense industrial pairings used when AI is unavailable.
# Keyed by lowercase keyword substrings; first match wins.
_FALLBACK_RULES: list[tuple[str, str, str, str]] = [
    # (keyword_a, keyword_b, rating, reason)
    ("paint",    "weld",     "X", "Paint fumes + welding spark — fire/explosion risk"),
    ("paint",    "solvent",  "A", "Shared solvent materials — must be co-located or adjacent"),
    ("weld",     "fabricat", "A", "Weld follows fab in production sequence"),
    ("fabricat", "assembl",  "I", "Fabricated parts move to assembly"),
    ("assembl",  "inspect",  "A", "Inspection gate immediately after assembly"),
    ("inspect",  "dispatch", "A", "Dispatch follows final inspection"),
    ("cnc",      "fabricat", "E", "CNC produces parts for fabrication"),
    ("cnc",      "weld",     "I", "Some CNC parts go directly to welding"),
    ("substat",  "heavy",    "E", "Substation must be near heavy-power machinery"),
    ("substat",  "paint",    "O", "Substation near paint — standard clearance"),
    ("fire ext", "paint",    "A", "Fire extinguisher must be immediately accessible to paint hazard"),
    ("fire ext", "weld",     "A", "Fire extinguisher must be immediately accessible to welding"),
    ("storage",  "fabricat", "E", "Raw material storage feeds fabrication"),
    ("storage",  "dispatch", "X", "Input storage and output dispatch should be separated"),
    ("office",   "heavy",    "X", "Offices must be isolated from heavy machinery noise/vibration"),
    ("office",   "paint",    "X", "Offices must be isolated from paint fumes"),
    ("toilet",   "paint",    "X", "Sanitary facilities must not be adjacent to hazardous processes"),
    ("toilet",   "storage",  "U", "No workflow relationship"),
]


def _fallback_chart(categories: tuple[str, ...]) -> RelationshipChart:
    """Build a deterministic fallback relationship chart.

    Uses a keyword-matching rule table.  All pairs not matched by any
    rule default to U (unimportant).  Always succeeds; never raises.
    """
    entries: list[RelationshipEntry] = []

    for cat_a, cat_b in itertools.combinations(sorted(categories), 2):
        a_lower = cat_a.lower()
        b_lower = cat_b.lower()

        rating = ClosenessRating.U
        reason = "No defined relationship — ordinary separation."

        for kw_a, kw_b, r_str, r_reason in _FALLBACK_RULES:
            a_hit = kw_a in a_lower or kw_a in b_lower
            b_hit = kw_b in a_lower or kw_b in b_lower
            if a_hit and b_hit:
                try:
                    rating = ClosenessRating(r_str)
                    reason = r_reason
                except ValueError:
                    pass
                break

        entries.append(
            RelationshipEntry(
                category_a=cat_a,
                category_b=cat_b,
                rating=rating,
                reason=reason,
                source="rule",
            )
        )

    logger.info("RelationshipChart: fallback chart built with %d entries.", len(entries))
    return RelationshipChart(entries=tuple(entries), is_fallback=True)


# ---------------------------------------------------------------------------
# Convenience helper: extract distinct categories from a machine list
# ---------------------------------------------------------------------------

def extract_categories(machines: tuple[MachineSpec, ...]) -> tuple[str, ...]:
    """Return distinct category strings from a machine list, sorted."""
    seen: set[str] = set()
    result: list[str] = []
    for m in machines:
        cat = _extract_category(m)
        if cat and cat not in seen:
            seen.add(cat)
            result.append(cat)
    return tuple(sorted(result))
