"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — SLP Layout Optimizer

Description:
Two-step optimizer implementing the placement algorithm
for the "optimized" placement mode:

  Step 1 — greedy_pack(): shelf-packing inside the real
  (possibly irregular) shapely boundary polygon. Guarantees
  zero overlaps and full containment within the real
  property line from iteration zero.

  Step 2 — optimize_layout(): simulated annealing that
  refines the greedy layout using the SLP relationship
  chart weights as the primary objective, with hard
  penalties for any overlap or setback violation that
  sneak in via a move.

All geometry is computed using shapely — no AABB.

Version:
0.8.0-beta add-on v4
-------------------------------------------------------
"""

from __future__ import annotations

import logging
import math
import random
import time
from typing import TYPE_CHECKING

from shapely.geometry import Polygon, box as shapely_box
from shapely.validation import make_valid

from engine.site_recommendation.site_model import (
    MachineSpec,
    PlacedMachine,
    PlacementResult,
    SiteBoundary,
    SiteInputSet,
)

if TYPE_CHECKING:
    from engine.site_recommendation.relationship_chart import RelationshipChart

logger = logging.getLogger(__name__)

# Penalty per hard-constraint violation in the SA objective
_OVERLAP_PENALTY: float = 1000.0
_SETBACK_PENALTY: float = 1000.0
# Bonus coefficient for space utilisation ratio (0–1)
_UTILISATION_BONUS: float = 50.0
# Minimum distance used in the attraction denominator to avoid division by zero
_MIN_DIST: float = 0.5
# Default simulated annealing time budget in seconds
_DEFAULT_MAX_SECONDS: float = 8.0
# SA temperature schedule parameters
_T_START: float = 100.0
_T_END: float = 0.1
# Nudge step size for SA move proposals (metres)
_NUDGE_STEP: float = 0.5


# ---------------------------------------------------------------------------
# Shapely helpers
# ---------------------------------------------------------------------------

def _machine_poly(pm: PlacedMachine) -> Polygon:
    """Return a shapely box for a PlacedMachine (rotation not yet supported)."""
    w, h = pm.machine.footprint_m
    return shapely_box(pm.x, pm.y, pm.x + w, pm.y + h)


def _boundary_poly(boundary: SiteBoundary) -> Polygon:
    """Convert a SiteBoundary to a validated shapely Polygon."""
    if not boundary.polygon:
        return Polygon()
    poly = Polygon(boundary.polygon)
    if not poly.is_valid:
        poly = make_valid(poly)
    return poly


def _min_setback(boundary: SiteBoundary) -> float:
    return min(boundary.setbacks_m.values(), default=0.0)


def _shrunk_boundary(boundary: SiteBoundary) -> Polygon:
    """Return the usable area polygon: real boundary buffered inward by setback."""
    poly = _boundary_poly(boundary)
    sb = _min_setback(boundary)
    if sb > 0.0:
        shrunk = poly.buffer(-sb)
        if shrunk.is_empty or not shrunk.is_valid:
            return poly  # fallback to full polygon if setback eats everything
        return shrunk
    return poly


# ---------------------------------------------------------------------------
# Step 1 — Greedy shelf packing
# ---------------------------------------------------------------------------

def greedy_pack(
    machines: tuple[MachineSpec, ...],
    boundary: SiteBoundary,
) -> PlacementResult:
    """Place machines using shelf packing inside the real (irregular) boundary.

    Machines are sorted by footprint area (largest first) to maximise
    packing density.  Each candidate position is validated with shapely
    geometry — not AABB:
      - site_poly.contains(machine_poly)  → true containment in property line
      - machine_poly.intersects(placed)   → real polygon overlap detection

    Any machine that cannot be placed within the boundary after exhausting
    all shelf positions is staged below the site (same convention as
    LinearProductionStrategy) so the result is always a complete
    PlacementResult.

    Parameters
    ----------
    machines:
        Machine specs to place.
    boundary:
        Site boundary and setback configuration.

    Returns
    -------
    PlacementResult
        Zero overlaps, all placed machines truly inside the boundary polygon.
    """
    site_poly = _shrunk_boundary(boundary)
    if site_poly.is_empty:
        logger.warning("greedy_pack: site polygon is empty — staging all machines.")
        return _stage_all(machines, boundary)

    bounds = site_poly.bounds  # (min_x, min_y, max_x, max_y)
    x_origin = bounds[0]
    y_origin = bounds[1]
    site_width = bounds[2] - bounds[0]

    # Sort by footprint area descending
    sorted_machines = sorted(
        machines,
        key=lambda m: m.footprint_m[0] * m.footprint_m[1],
        reverse=True,
    )

    placed: list[PlacedMachine] = []
    placed_polys: list[Polygon] = []

    # Shelf state
    shelf_x = x_origin
    shelf_y = y_origin
    shelf_height = 0.0

    for machine in sorted_machines:
        w, h = machine.footprint_m
        placed_pm = _try_place_on_shelves(
            machine, w, h,
            shelf_x, shelf_y, shelf_height,
            site_poly, placed_polys,
            x_origin, y_origin, site_width,
        )

        if placed_pm is not None:
            pm_poly = _machine_poly(placed_pm)
            placed_polys.append(pm_poly)
            placed.append(placed_pm)
            # Advance shelf cursor
            new_x = placed_pm.x + w
            new_h = max(shelf_height, h)
            if placed_pm.x == x_origin and placed_pm.y > shelf_y:
                # New shelf started
                shelf_y = placed_pm.y
                shelf_x = x_origin + w
                shelf_height = h
            else:
                shelf_x = new_x
                shelf_height = max(shelf_height, h)
        else:
            # Stage below the boundary
            staged = _stage_machine(machine, boundary, placed)
            placed.append(staged)

    min_x, min_y, _, _ = boundary.bounding_box()
    logger.info(
        "greedy_pack: placed %d machines inside boundary, %d staged outside.",
        sum(1 for pm in placed if pm.y >= min_y),
        sum(1 for pm in placed if pm.y < min_y),
    )

    site_input = SiteInputSet(boundary=boundary, machines=machines)
    return PlacementResult(placements=tuple(placed), site=site_input)


def _try_place_on_shelves(
    machine: MachineSpec,
    w: float, h: float,
    shelf_x: float, shelf_y: float, shelf_height: float,
    site_poly: Polygon,
    placed_polys: list[Polygon],
    x_origin: float, y_origin: float,
    site_width: float,
) -> PlacedMachine | None:
    """Try to place a machine in the current shelf, then new shelves."""
    bounds = site_poly.bounds
    y_max = bounds[3]

    # Try current shelf position
    if _valid_position(w, h, shelf_x, shelf_y, site_poly, placed_polys):
        return PlacedMachine(machine=machine, x=shelf_x, y=shelf_y)

    # Sweep the current shelf row
    x = x_origin
    while x + w <= bounds[2]:
        if _valid_position(w, h, x, shelf_y, site_poly, placed_polys):
            return PlacedMachine(machine=machine, x=x, y=shelf_y)
        x += _NUDGE_STEP

    # Try new shelf rows
    current_y = shelf_y + max(shelf_height, h)
    while current_y + h <= y_max:
        x = x_origin
        while x + w <= bounds[2]:
            if _valid_position(w, h, x, current_y, site_poly, placed_polys):
                return PlacedMachine(machine=machine, x=x, y=current_y)
            x += _NUDGE_STEP
        current_y += _NUDGE_STEP

    return None


def _valid_position(
    w: float, h: float,
    x: float, y: float,
    site_poly: Polygon,
    placed_polys: list[Polygon],
) -> bool:
    """Return True iff the machine box fits inside site_poly without overlapping placed_polys."""
    candidate = shapely_box(x, y, x + w, y + h)
    if not site_poly.contains(candidate):
        return False
    for existing in placed_polys:
        if candidate.intersects(existing):
            return False
    return True


def _stage_machine(
    machine: MachineSpec,
    boundary: SiteBoundary,
    already_placed: list[PlacedMachine],
) -> PlacedMachine:
    """Stage a machine below the site boundary (sentinel position)."""
    min_x, min_y, _, _ = boundary.bounding_box()
    sb = _min_setback(boundary)
    offset = len([pm for pm in already_placed if pm.y < min_y]) * (machine.footprint_m[0] + 1.0)
    return PlacedMachine(
        machine=machine,
        x=min_x + sb + offset,
        y=min_y - machine.footprint_m[1] - 2.0,
    )


def _stage_all(machines: tuple[MachineSpec, ...], boundary: SiteBoundary) -> PlacementResult:
    """Fallback: stage all machines outside boundary when polygon is empty."""
    min_x, min_y, _, _ = boundary.bounding_box()
    placements = tuple(
        PlacedMachine(machine=m, x=min_x + i * (m.footprint_m[0] + 1.0), y=min_y - 5.0)
        for i, m in enumerate(machines)
    )
    return PlacementResult(
        placements=placements,
        site=SiteInputSet(boundary=boundary, machines=machines),
    )


# ---------------------------------------------------------------------------
# Step 2 — Simulated annealing refinement
# ---------------------------------------------------------------------------

def optimize_layout(
    initial: PlacementResult,
    chart: RelationshipChart,
    boundary: SiteBoundary,
    max_seconds: float = _DEFAULT_MAX_SECONDS,
) -> PlacementResult:
    """Refine a greedy-packed layout using simulated annealing.

    Objective function (higher is better):
      + relationship score: weight / max(dist, MIN_DIST)  for positive weights (attraction)
      + relationship score: weight * dist                  for X-rated pairs (repulsion)
      - OVERLAP_PENALTY per shapely-detected overlap
      - SETBACK_PENALTY per machine outside the shrunk boundary
      + UTILISATION_BONUS * area_utilisation_ratio

    The SA loop runs until max_seconds is exceeded.  The best-seen
    result is returned — never the last (potentially degraded) state.

    Parameters
    ----------
    initial:
        Zero-overlap starting layout from greedy_pack().
    chart:
        SLP relationship chart providing weight_for().
    boundary:
        Site boundary used for containment and setback checks.
    max_seconds:
        Hard time budget — returns best found when exceeded.

    Returns
    -------
    PlacementResult
        Best layout found within the time budget.
    """
    site_poly = _shrunk_boundary(boundary)
    current = list(initial.placements)
    best = list(current)
    best_score = _objective(current, chart, site_poly)

    n = len(current)
    if n < 2:
        return initial

    t_start = time.monotonic()
    t_end = t_start + max_seconds
    iteration = 0

    # Temperature cooling: exponential schedule
    def temperature(elapsed: float) -> float:
        ratio = elapsed / max_seconds
        ratio = min(ratio, 1.0)
        return _T_START * ((_T_END / _T_START) ** ratio)

    rng = random.Random(42)  # deterministic seed for reproducibility

    while True:
        now = time.monotonic()
        if now >= t_end:
            break
        elapsed = now - t_start
        T = temperature(elapsed)
        iteration += 1

        # Propose a move: swap two machines' positions or nudge one
        move_type = rng.random()
        if move_type < 0.5 and n >= 2:
            # Swap two machines' (x, y) positions
            i, j = rng.sample(range(n), 2)
            proposal = list(current)
            pm_i, pm_j = proposal[i], proposal[j]
            proposal[i] = PlacedMachine(machine=pm_i.machine, x=pm_j.x, y=pm_j.y,
                                        rotation_deg=pm_i.rotation_deg)
            proposal[j] = PlacedMachine(machine=pm_j.machine, x=pm_i.x, y=pm_i.y,
                                        rotation_deg=pm_j.rotation_deg)
        else:
            # Nudge one machine in a random direction
            i = rng.randrange(n)
            dx = rng.choice([-_NUDGE_STEP, 0.0, _NUDGE_STEP])
            dy = rng.choice([-_NUDGE_STEP, 0.0, _NUDGE_STEP])
            if dx == 0.0 and dy == 0.0:
                continue
            old = current[i]
            proposal = list(current)
            proposal[i] = PlacedMachine(
                machine=old.machine,
                x=old.x + dx,
                y=old.y + dy,
                rotation_deg=old.rotation_deg,
            )

        # Score the proposal
        proposal_score = _objective(proposal, chart, site_poly)
        delta = proposal_score - best_score

        # Accept condition
        if proposal_score > _objective(current, chart, site_poly):
            current = proposal
        elif T > 0 and rng.random() < math.exp(delta / T):
            current = proposal  # accept worse with annealing probability

        # Track best
        current_score = _objective(current, chart, site_poly)
        if current_score > best_score:
            best = list(current)
            best_score = current_score

    elapsed_total = time.monotonic() - t_start
    logger.info(
        "optimize_layout: SA finished %d iterations in %.2fs, best score=%.1f.",
        iteration,
        elapsed_total,
        best_score,
    )

    return PlacementResult(
        placements=tuple(best),
        site=initial.site,
    )


def _objective(
    placements: list[PlacedMachine],
    chart: RelationshipChart,
    site_poly: Polygon,
) -> float:
    """Compute the SA objective value for a layout (higher is better)."""
    score = 0.0
    polys = [_machine_poly(pm) for pm in placements]

    # Relationship score
    for i in range(len(placements)):
        for j in range(i + 1, len(placements)):
            weight = chart.weight_for(placements[i].machine, placements[j].machine)
            if weight == 0:
                continue
            dist = polys[i].distance(polys[j])
            if weight > 0:
                # Attraction: reward proximity
                score += weight / max(dist, _MIN_DIST)
            else:
                # Repulsion (X): reward distance
                score += weight * dist  # weight is negative, larger dist = less penalty

    # Hard constraint penalties
    for i in range(len(placements)):
        # Setback / containment penalty
        if not site_poly.contains(polys[i]) and not site_poly.is_empty:
            score -= _SETBACK_PENALTY
        # Overlap penalties
        for j in range(i + 1, len(placements)):
            if polys[i].intersects(polys[j]):
                score -= _OVERLAP_PENALTY

    # Packing efficiency bonus
    total_machine_area = sum(
        pm.machine.footprint_m[0] * pm.machine.footprint_m[1]
        for pm in placements
    )
    site_area = site_poly.area if not site_poly.is_empty else 1.0
    if site_area > 0:
        utilisation = min(total_machine_area / site_area, 1.0)
        score += _UTILISATION_BONUS * utilisation

    return score


# ---------------------------------------------------------------------------
# Utility: area utilisation ratio (used in scoring and tests)
# ---------------------------------------------------------------------------

def space_utilisation_ratio(placements: list[PlacedMachine], boundary: SiteBoundary) -> float:
    """Return the ratio of total machine footprint area to usable site area (0–1)."""
    site_poly = _shrunk_boundary(boundary)
    if site_poly.is_empty or site_poly.area == 0:
        return 0.0
    total = sum(
        pm.machine.footprint_m[0] * pm.machine.footprint_m[1]
        for pm in placements
    )
    return min(total / site_poly.area, 1.0)
