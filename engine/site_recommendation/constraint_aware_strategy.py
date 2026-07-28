"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — Constraint-Aware Placement Strategy

Description:
Concrete placement strategy that places machines into
AI-suggested zones while respecting physical constraints.
Inherits BasePlacementStrategy (read-only import) and
provides a no-op execute() adapter so the abstract
interface is satisfied without requiring the existing
project/rule types.

Version:
0.7.0-beta add-on
-------------------------------------------------------
"""

from __future__ import annotations

import logging
import math

from core.placement.base_strategy import BasePlacementStrategy
from engine.site_recommendation.site_model import (
    PlacedMachine,
    PlacementResult,
    SiteInputSet,
    ZoneSuggestion,
)

logger = logging.getLogger(__name__)


class ConstraintAwareStrategy(BasePlacementStrategy):
    """Places machines into AI-suggested zones with constraint awareness.

    The real entry point is ``place()``.  The inherited abstract method
    ``execute()`` is implemented as a thin no-op adapter so this class
    satisfies the ``BasePlacementStrategy`` interface without requiring
    the existing ``project`` / ``rule`` types from the legacy engine.
    """

    # ------------------------------------------------------------------
    # Abstract interface adapter (satisfies BasePlacementStrategy)
    # ------------------------------------------------------------------

    def execute(self, project, rule) -> None:  # type: ignore[override]
        """No-op adapter satisfying BasePlacementStrategy.execute().

        This strategy is driven by ``place()`` directly.  Callers using
        the legacy project/rule interface will receive no-op behaviour;
        they should call ``place()`` instead.
        """
        logger.debug(
            "ConstraintAwareStrategy.execute() called via legacy interface — "
            "no operation performed.  Use place() for site recommendation."
        )

    # ------------------------------------------------------------------
    # Real entry point
    # ------------------------------------------------------------------

    def place(
        self,
        site: SiteInputSet,
        zones: tuple[ZoneSuggestion, ...],
    ) -> PlacementResult:
        """Assign each machine a physical position within an appropriate zone.

        Algorithm
        ---------
        1. For each machine, find the first zone whose
           ``allowed_machine_codes`` contains the machine's code
           (or any zone if ``allowed_machine_codes`` is empty).
        2. Within the chosen zone, place the machine on a grid starting
           from the zone origin, advancing column-by-column and wrapping
           to the next row when the zone width is exhausted.
        3. Apply a service clearance gap between machines equal to the
           maximum ``clearance_service_m`` of adjacent machines.
        4. Machines that cannot fit in any zone are placed at the site
           origin (after setback) as a last resort — this is logged as a
           warning so the constraint checker can flag it.

        Parameters
        ----------
        site:
            The site input containing boundary and machine specs.
        zones:
            Zone suggestions produced by AIZoneAdvisor.

        Returns
        -------
        PlacementResult
            All machines placed; no machine is left out.
        """
        if not zones:
            logger.warning(
                "ConstraintAwareStrategy.place(): no zones provided — "
                "placing all machines in a single default zone."
            )
            zones = self._default_zone(site)

        # Track (zone_id → cursor) so each zone advances independently
        # cursor = [current_x, current_y, row_height, zone_polygon]
        zone_cursors: dict[str, _ZoneCursor] = {
            z.zone_id: _ZoneCursor(z) for z in zones
        }

        placed: list[PlacedMachine] = []
        min_x, min_y, _, _ = site.boundary.bounding_box()
        min_setback = min(site.boundary.setbacks_m.values(), default=0.0)
        fallback_x = min_x + min_setback
        fallback_y = min_y + min_setback

        for machine in site.machines:
            target_zone = self._select_zone(machine.code, zones)

            if target_zone is not None:
                cursor = zone_cursors[target_zone.zone_id]
                x, y = cursor.next_position(machine)
            else:
                logger.warning(
                    "ConstraintAwareStrategy.place(): no zone matched machine '%s' — "
                    "placing at fallback origin (%s, %s).",
                    machine.code,
                    fallback_x,
                    fallback_y,
                )
                x, y = fallback_x, fallback_y

            placed.append(PlacedMachine(machine=machine, x=x, y=y))

        logger.info(
            "ConstraintAwareStrategy.place(): placed %d machine(s) across %d zone(s).",
            len(placed),
            len(zones),
        )

        return PlacementResult(placements=tuple(placed), site=site)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _select_zone(
        machine_code: str,
        zones: tuple[ZoneSuggestion, ...],
    ) -> ZoneSuggestion | None:
        """Return the first zone whose allowed_machine_codes includes the code.

        Falls back to the first zone with an empty allow-list (open zone).
        Returns None only when every zone has an explicit list that
        excludes this machine.
        """
        open_zones: list[ZoneSuggestion] = []
        for zone in zones:
            if not zone.allowed_machine_codes:
                open_zones.append(zone)
            elif machine_code in zone.allowed_machine_codes:
                return zone
        return open_zones[0] if open_zones else None

    @staticmethod
    def _default_zone(site: SiteInputSet) -> tuple[ZoneSuggestion, ...]:
        """Create a single catch-all zone covering the full boundary."""
        min_x, min_y, max_x, max_y = site.boundary.bounding_box()
        sb = min(site.boundary.setbacks_m.values(), default=0.0)
        x0, y0 = min_x + sb, min_y + sb
        x1, y1 = max_x - sb, max_y - sb
        if x1 <= x0:
            x1 = x0 + 1.0
        if y1 <= y0:
            y1 = y0 + 1.0
        return (
            ZoneSuggestion(
                zone_id="Z-DEFAULT",
                label="Default Zone",
                polygon=((x0, y0), (x1, y0), (x1, y1), (x0, y1)),
                allowed_machine_codes=(),
            ),
        )


class _ZoneCursor:
    """Tracks the next available position within a single zone.

    Implements a simple row-major grid layout within the zone's
    bounding box, advancing by (machine_width + clearance) per column
    and wrapping to a new row when the zone width is exhausted.
    """

    _DEFAULT_CLEARANCE: float = 1.0  # metres between machines

    def __init__(self, zone: ZoneSuggestion) -> None:
        self._zone = zone
        xs = [p[0] for p in zone.polygon]
        ys = [p[1] for p in zone.polygon]
        self._x0 = min(xs) if xs else 0.0
        self._y0 = min(ys) if ys else 0.0
        self._x1 = max(xs) if xs else 10.0
        self._y1 = max(ys) if ys else 10.0
        self._cursor_x = self._x0
        self._cursor_y = self._y0
        self._row_height = 0.0

    def next_position(self, machine) -> tuple[float, float]:
        """Advance the cursor and return (x, y) for the next machine.

        Parameters
        ----------
        machine:
            ``MachineSpec`` providing footprint_m and clearance_service_m.

        Returns
        -------
        tuple[float, float]
            Bottom-left corner position for the machine.
        """
        w, h = machine.footprint_m
        gap = max(self._DEFAULT_CLEARANCE, machine.clearance_service_m)

        # Wrap to next row if machine doesn't fit in current row
        if self._cursor_x + w > self._x1 and self._cursor_x > self._x0:
            self._cursor_x = self._x0
            self._cursor_y += self._row_height + gap
            self._row_height = 0.0

        # Clamp to zone — don't let positions go outside even if overcrowded
        x = min(self._cursor_x, self._x1 - w if self._x1 - w > self._x0 else self._x0)
        y = min(self._cursor_y, self._y1 - h if self._y1 - h > self._y0 else self._y0)

        # Advance cursor for the next machine
        self._cursor_x += w + gap
        self._row_height = max(self._row_height, h)

        return (x, y)
