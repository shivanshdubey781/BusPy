"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — Linear Production Placement Strategy

Description:
Groups equipment by their assigned shop and places them inside
the corresponding shop sub-boundaries in production sequence order.
Utility and unplaced machines are staged outside the site boundary.

Version:
0.7.0-beta add-on v2
-------------------------------------------------------
"""

from __future__ import annotations

import logging
from typing import Sequence

from core.placement.base_strategy import BasePlacementStrategy
from engine.site_recommendation.site_model import (
    PlacedMachine,
    PlacementResult,
    SiteInputSet,
    ZoneSuggestion,
)

logger = logging.getLogger(__name__)

PRODUCTION_SEQUENCE = (
    "Fabrication Shop",
    "Welding Shop",
    "Paint Shop",
    "Assembly Shop",
    "Final Assembly Shop",
    "Inspection Bay",
)

# Utility / plant-wide areas
UTILITY_AREAS = {
    "Substation",
    "Pump House",
    "Gas Yard",
    "Server Room",
    "Compressor Room",
}


class LinearProductionStrategy(BasePlacementStrategy):
    """Places machines in shop sub-boundaries following a linear sequence."""

    def execute(self, project, rule) -> None:
        """Satisfies the BasePlacementStrategy interface."""
        logger.debug("LinearProductionStrategy.execute() called via legacy interface.")

    def place(self, site: SiteInputSet, zones=None) -> PlacementResult:
        """Place machines inside their assigned shop boundaries, staging the rest.

        Parameters
        ----------
        site:
            The site input containing boundary and machine specs.
        zones:
            Ignored in linear production strategy.

        Returns
        -------
        PlacementResult
        """
        # 1. Group machines by assigned_area
        grouped: dict[str | None, list[PlacedMachine]] = {}
        unplaced_machines = []
        
        # Determine global site boundary coordinates for staging offsets
        g_min_x, g_min_y, g_max_x, g_max_y = site.boundary.bounding_box()
        
        placed: list[PlacedMachine] = []

        # Find sub-boundaries maps
        sub_bounds = site.boundary.sub_boundaries or {}

        # 2. Iterate through each machine spec and place inside its sub-boundary
        for machine in site.machines:
            area = machine.assigned_area
            
            # Check if this area is defined in our sub-boundaries
            if area and area in sub_bounds:
                poly = sub_bounds[area]
                if not poly:
                    unplaced_machines.append(machine)
                    continue
                
                # Bounding box of the shop sub-boundary
                xs = [p[0] for p in poly]
                ys = [p[1] for p in poly]
                min_x, min_y = min(xs), min(ys)
                max_x, max_y = max(xs), max(ys)
                
                # Filter already placed machines in this shop to advance row-major cursor
                shop_placed = [pm for pm in placed if pm.machine.assigned_area == area]
                
                # Simple row-major layout within shop
                cursor_x = min_x + 1.0
                cursor_y = min_y + 1.0
                row_height = 0.0
                
                w, h = machine.footprint_m
                gap = max(1.0, machine.clearance_service_m)
                
                for pm in shop_placed:
                    pm_w, pm_h = pm.machine.footprint_m
                    pm_gap = max(1.0, pm.machine.clearance_service_m)
                    
                    # Advance cursor
                    cursor_x += pm_w + pm_gap
                    row_height = max(row_height, pm_h)
                    
                    # Wrap row if needed
                    if cursor_x + w > max_x - 1.0 and cursor_x > min_x + 1.0:
                        cursor_x = min_x + 1.0
                        cursor_y += row_height + gap
                        row_height = 0.0
                
                # Check wrapping for current machine
                if cursor_x + w > max_x - 1.0 and cursor_x > min_x + 1.0:
                    cursor_x = min_x + 1.0
                    cursor_y += row_height + gap
                
                # Keep machine inside shop bounding box
                x = min(cursor_x, max_x - w if max_x - w > min_x else min_x)
                y = min(cursor_y, max_y - h if max_y - h > min_y else min_y)
                
                placed.append(PlacedMachine(machine=machine, x=x, y=y))
            else:
                unplaced_machines.append(machine)

        # 3. Stage unplaced machines outside the main site boundary in a strip
        for idx, machine in enumerate(unplaced_machines):
            # Coordinates below and to the left of the main boundary
            x = g_min_x - 20.0 - (idx * 15.0)
            y = g_min_y - 20.0
            placed.append(PlacedMachine(machine=machine, x=x, y=y))
            
            logger.warning(
                "LinearProductionStrategy: machine '%s' is unplaced (no shop sub-boundary "
                "defined for area '%s'). Staged at (%s, %s).",
                machine.code,
                machine.assigned_area,
                x,
                y
            )

        return PlacementResult(placements=tuple(placed), site=site)
