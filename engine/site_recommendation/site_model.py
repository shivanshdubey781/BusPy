"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — Site Data Model

Description:
Pure dataclasses representing site boundaries,
machine specs, placement results, zone suggestions,
and constraint/score summaries.  No dependency on
existing models or database layers.

Version:
0.7.0-beta add-on
-------------------------------------------------------
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# Input models
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SiteBoundary:
    """Defines the physical boundary polygon of the site.

    Parameters
    ----------
    polygon:
        Ordered sequence of (x, y) vertices in metres, forming a closed
        polygon.  The last vertex is implicitly connected to the first.
    setbacks_m:
        Mapping of cardinal direction → minimum setback in metres
        (e.g. {"north": 3.0, "south": 3.0, "east": 1.5, "west": 1.5}).
    utilities:
        Arbitrary metadata about available utilities at the site
        (e.g. {"power_phase": 3, "water_pressure_bar": 4.5}).
    sub_boundaries:
        Named phase/shop polygons, e.g. {"Fabrication Shop": ((0, 0), (10, 0), ...)}
    """

    polygon: tuple[tuple[float, float], ...]
    setbacks_m: dict[str, float] = field(default_factory=dict)
    utilities: dict[str, Any] = field(default_factory=dict)
    sub_boundaries: dict[str, tuple[tuple[float, float], ...]] = field(default_factory=dict)

    def bounding_box(self) -> tuple[float, float, float, float]:
        """Return (min_x, min_y, max_x, max_y) of the boundary polygon."""
        if not self.polygon:
            return (0.0, 0.0, 0.0, 0.0)
        xs = [p[0] for p in self.polygon]
        ys = [p[1] for p in self.polygon]
        return (min(xs), min(ys), max(xs), max(ys))


@dataclass(frozen=True)
class MachineSpec:
    """Specification for a single machine to be placed on the site.

    Parameters
    ----------
    code:
        Unique machine identifier (e.g. "CNC-01").
    footprint_m:
        (width, height) in metres.
    power_kw:
        Electrical power demand in kilowatts.
    phase:
        Electrical supply phase (1 or 3).
    label:
        Human-readable name/description (optional).
    assigned_area:
        Named shop/phase area this machine is assigned to (optional).
    heat_output:
        Qualitative heat emission level ("normal", "high", "critical").
    vibration:
        Qualitative vibration level ("normal", "high").
    fire_class:
        Optional fire hazard class (e.g. "A", "B", "C") — triggers
        3 m separation rule when set.
    noise_db:
        Peak operating noise in decibels (optional).
    clearance_service_m:
        Minimum service access clearance required around the machine,
        in metres.  Defaults to 1.0 m.
    """

    code: str
    footprint_m: tuple[float, float]
    power_kw: float
    phase: int
    label: str = ""
    assigned_area: str | None = None
    heat_output: str = "normal"
    vibration: str = "normal"
    fire_class: str | None = None
    noise_db: float | None = None
    clearance_service_m: float = 1.0
    category: str = ""  # Ground-truth category from xlsx import; empty for manually-typed machines



@dataclass(frozen=True)
class SiteInputSet:
    """Top-level input to the site recommendation engine."""

    boundary: SiteBoundary
    machines: tuple[MachineSpec, ...]


# ---------------------------------------------------------------------------
# Output / result models
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PlacedMachine:
    """A machine that has been assigned a position on the site."""

    machine: MachineSpec
    x: float
    y: float
    rotation_deg: float = 0.0


@dataclass(frozen=True)
class PlacementResult:
    """Collection of placed machines together with their originating site."""

    placements: tuple[PlacedMachine, ...]
    site: SiteInputSet


# ---------------------------------------------------------------------------
# Zone suggestion models
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ZoneSuggestion:
    """A rectangular / polygonal zone recommended by the AI advisor.

    Parameters
    ----------
    zone_id:
        Short identifier (e.g. "Z1", "Z-HEAVY").
    label:
        Human-readable zone label (e.g. "Heavy Machinery Zone").
    polygon:
        Ordered (x, y) vertices in metres describing the zone boundary.
    allowed_machine_codes:
        Machine codes that should be placed within this zone.
        Empty tuple means any machine is permitted.
    """

    zone_id: str
    label: str
    polygon: tuple[tuple[float, float], ...]
    allowed_machine_codes: tuple[str, ...] = field(default_factory=tuple)


# ---------------------------------------------------------------------------
# Constraint / validation models
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ConstraintViolation:
    """Describes a single constraint violation in a layout."""

    machine_code: str
    rule: str
    description: str


@dataclass(frozen=True)
class ConstraintReport:
    """Aggregated result of all constraint checks on a placement result."""

    violations: tuple[ConstraintViolation, ...]
    passed: bool

    @classmethod
    def ok(cls) -> "ConstraintReport":
        """Convenience constructor for a pass result with no violations."""
        return cls(violations=(), passed=True)


# ---------------------------------------------------------------------------
# Score summary model
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class FactoryScoreSummary:
    """Condensed scoring result returned from the layout scorer."""

    factory_score: float
    factory_readiness: str
    details: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Engine-level result
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SiteRecommendationResult:
    """Complete output of the SiteRecommendationEngine."""

    placement_result: PlacementResult
    constraint_report: ConstraintReport
    score_summary: FactoryScoreSummary
    zones_used: tuple[ZoneSuggestion, ...]
    ai_provider_used: str = "fallback"
    relationship_chart: Any | None = None  # RelationshipChart when placement_mode=="optimized"
