"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — Constraint Rules

Description:
Pure functions for checking physical and regulatory
constraints on a machine placement result.  No I/O,
no external dependencies — fully unit-testable in
isolation.

Version:
0.7.0-beta add-on
-------------------------------------------------------
"""

from __future__ import annotations

import math

from engine.site_recommendation.site_model import (
    ConstraintReport,
    ConstraintViolation,
    PlacedMachine,
    PlacementResult,
    SiteBoundary,
)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_ELECTRICAL_CLEARANCE_M: float = 1.0  # minimum between any two machines
_FIRE_SEPARATION_M: float = 3.0       # minimum if either machine has fire_class
_HIGH_VOLTAGE_THRESHOLD_KW: float = 50.0  # machines above this are "high voltage"


# ---------------------------------------------------------------------------
# Geometry helpers (private)
# ---------------------------------------------------------------------------

def _is_unplaced(pm: PlacedMachine, boundary: SiteBoundary) -> bool:
    """Return True if the machine is staged/unplaced outside the site boundary."""
    if not boundary.polygon:
        return False
    min_x, min_y, _, _ = boundary.bounding_box()
    # Sentinels placed by LinearProductionStrategy are placed below or left of the min bounds
    return pm.x < min_x or pm.y < min_y


def _machine_rect(pm: PlacedMachine) -> tuple[float, float, float, float]:
    """Return axis-aligned bounding box (x0, y0, x1, y1) for a PlacedMachine.

    Rotation is currently not applied to the AABB — treated as 0 °.
    Future versions can expand this to use OBB intersection.
    """
    w, h = pm.machine.footprint_m
    # Anchor is the bottom-left corner of the machine
    return (pm.x, pm.y, pm.x + w, pm.y + h)


def _rects_overlap(r1: tuple[float, float, float, float],
                   r2: tuple[float, float, float, float],
                   gap: float = 0.0) -> bool:
    """Return True if two AABBs overlap (or are closer than `gap` metres)."""
    x0a, y0a, x1a, y1a = r1
    x0b, y0b, x1b, y1b = r2
    return not (
        x1a + gap <= x0b
        or x1b + gap <= x0a
        or y1a + gap <= y0b
        or y1b + gap <= y0a
    )


def _machine_centre(pm: PlacedMachine) -> tuple[float, float]:
    """Return the centre (cx, cy) of a placed machine's bounding box."""
    w, h = pm.machine.footprint_m
    return (pm.x + w / 2.0, pm.y + h / 2.0)


def _distance_between_machines(a: PlacedMachine, b: PlacedMachine) -> float:
    """Euclidean distance between the centres of two placed machines."""
    cx_a, cy_a = _machine_centre(a)
    cx_b, cy_b = _machine_centre(b)
    return math.sqrt((cx_b - cx_a) ** 2 + (cy_b - cy_a) ** 2)


# ---------------------------------------------------------------------------
# Public constraint functions
# ---------------------------------------------------------------------------

def check_setback(point: tuple[float, float], boundary: SiteBoundary) -> bool:
    """Check whether a point lies within the required setback from the boundary.

    Uses the minimum of all defined setback values as a uniform buffer.
    Returns True if the point is inside the valid (setback-reduced) area.

    Parameters
    ----------
    point:
        (x, y) coordinate to test in metres.
    boundary:
        Site boundary with polygon and setbacks_m mapping.
    """
    if not boundary.polygon:
        return True  # no boundary defined — trivially pass

    min_setback = min(boundary.setbacks_m.values(), default=0.0)
    min_x, min_y, max_x, max_y = boundary.bounding_box()

    effective_min_x = min_x + min_setback
    effective_min_y = min_y + min_setback
    effective_max_x = max_x - min_setback
    effective_max_y = max_y - min_setback

    px, py = point
    return (
        effective_min_x <= px <= effective_max_x
        and effective_min_y <= py <= effective_max_y
    )


def check_no_overlap(
    placements: tuple[PlacedMachine, ...],
) -> list[ConstraintViolation]:
    """Detect any pairs of machines whose footprints physically overlap.

    Parameters
    ----------
    placements:
        Tuple of all placed machines to check.

    Returns
    -------
    list[ConstraintViolation]
        One violation entry per overlapping pair, referencing the first
        machine's code.  Empty list when all machines are clear.
    """
    violations: list[ConstraintViolation] = []
    n = len(placements)

    for i in range(n):
        for j in range(i + 1, n):
            a = placements[i]
            b = placements[j]
            if _rects_overlap(_machine_rect(a), _machine_rect(b)):
                violations.append(
                    ConstraintViolation(
                        machine_code=a.machine.code,
                        rule="NO_OVERLAP",
                        description=(
                            f"Machine '{a.machine.code}' footprint overlaps "
                            f"with '{b.machine.code}'"
                        ),
                    )
                )
    return violations


def check_electrical_clearance(a: PlacedMachine, b: PlacedMachine) -> bool:
    """Return True if two high-voltage machines maintain sufficient clearance.

    Clearance is only enforced when both machines exceed the high-voltage
    power threshold.  Non-high-voltage pairs always pass.

    Parameters
    ----------
    a, b:
        The two machines to compare.
    """
    a_hv = a.machine.power_kw >= _HIGH_VOLTAGE_THRESHOLD_KW
    b_hv = b.machine.power_kw >= _HIGH_VOLTAGE_THRESHOLD_KW
    if not (a_hv and b_hv):
        return True  # at least one machine is not high-voltage → pass

    dist = _distance_between_machines(a, b)
    # Subtract half-widths so we compare edge-to-edge rather than centre-to-centre
    wa, ha = a.machine.footprint_m
    wb, hb = b.machine.footprint_m
    edge_dist = dist - (math.sqrt(wa ** 2 + ha ** 2) / 2.0) - (math.sqrt(wb ** 2 + hb ** 2) / 2.0)
    return edge_dist >= _ELECTRICAL_CLEARANCE_M


def check_fire_separation(a: PlacedMachine, b: PlacedMachine) -> bool:
    """Return True if fire-classed machines maintain the required separation.

    The 3 m separation rule is triggered when either machine has a non-None
    fire_class.

    Parameters
    ----------
    a, b:
        The two machines to compare.
    """
    if a.machine.fire_class is None and b.machine.fire_class is None:
        return True  # neither is fire-classed → pass

    dist = _distance_between_machines(a, b)
    wa, ha = a.machine.footprint_m
    wb, hb = b.machine.footprint_m
    edge_dist = dist - (math.sqrt(wa ** 2 + ha ** 2) / 2.0) - (math.sqrt(wb ** 2 + hb ** 2) / 2.0)
    return edge_dist >= _FIRE_SEPARATION_M


def validate_layout(result: PlacementResult) -> ConstraintReport:
    """Run all constraint checks on a PlacementResult and produce a report.

    Checks performed (in order):
    1. Setback compliance for every placed machine's anchor point
    2. No-overlap between any pair of machine footprints
    3. Electrical clearance between high-voltage machine pairs
    4. Fire separation between fire-classed machine pairs

    Parameters
    ----------
    result:
        The placement result containing all positioned machines and the
        originating site description.

    Returns
    -------
    ConstraintReport
        ``passed=True`` when no violations were found.
    """
    violations: list[ConstraintViolation] = []
    placements = result.placements
    boundary = result.site.boundary

    # Filter out unplaced machines for setback/overlap/pairwise checks
    placed_placements = [p for p in placements if not _is_unplaced(p, boundary)]
    unplaced_placements = [p for p in placements if _is_unplaced(p, boundary)]

    # --- Check 0: Report unplaced machines ---
    for pm in unplaced_placements:
        violations.append(
            ConstraintViolation(
                machine_code=pm.machine.code,
                rule="UNPLACED",
                description=(
                    f"Machine '{pm.machine.code}' is unplaced: assigned area "
                    f"'{pm.machine.assigned_area}' has no defined sub-boundary."
                )
            )
        )

    # --- Check 1: setback ---
    for pm in placed_placements:
        if not check_setback((pm.x, pm.y), boundary):
            violations.append(
                ConstraintViolation(
                    machine_code=pm.machine.code,
                    rule="SETBACK",
                    description=(
                        f"Machine '{pm.machine.code}' anchor ({pm.x:.1f}, {pm.y:.1f}) "
                        f"violates site setback requirements"
                    ),
                )
            )

    # --- Check 2: no overlap ---
    violations.extend(check_no_overlap(tuple(placed_placements)))

    # --- Checks 3 & 4: pairwise electrical + fire ---
    n = len(placed_placements)
    for i in range(n):
        for j in range(i + 1, n):
            a = placed_placements[i]
            b = placed_placements[j]

            if not check_electrical_clearance(a, b):
                violations.append(
                    ConstraintViolation(
                        machine_code=a.machine.code,
                        rule="ELECTRICAL_CLEARANCE",
                        description=(
                            f"High-voltage machines '{a.machine.code}' and "
                            f"'{b.machine.code}' are too close "
                            f"(require ≥ {_ELECTRICAL_CLEARANCE_M} m edge clearance)"
                        ),
                    )
                )

            if not check_fire_separation(a, b):
                violations.append(
                    ConstraintViolation(
                        machine_code=a.machine.code,
                        rule="FIRE_SEPARATION",
                        description=(
                            f"Fire-classed machine(s) '{a.machine.code}' / "
                            f"'{b.machine.code}' lack the required "
                            f"{_FIRE_SEPARATION_M} m separation"
                        ),
                    )
                )

    return ConstraintReport(
        violations=tuple(violations),
        passed=len(violations) == 0,
    )
