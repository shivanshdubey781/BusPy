"""
=========================================================
CEP Route Planner
Version : 0.4.0
Package : EP-08 Package-38
=========================================================

Creates a continuous engineering route from the
production process.

Pipeline

Production Process
        ↓
Route Planner
        ↓
Spatial Resolver
        ↓
Orthogonal Router
        ↓
Path Builder
"""

from dataclasses import dataclass


# ---------------------------------------------------------
# Route Segment
# ---------------------------------------------------------

@dataclass
class RouteSegment:

    step_name: str

    source_building: object

    destination_building: object


# ---------------------------------------------------------
# Route Planner
# ---------------------------------------------------------

class RoutePlanner:

    def __init__(self):

        self.segments = []

    # -----------------------------------------------------

    def clear(self):

        self.segments.clear()

    # -----------------------------------------------------

    def add_segment(
        self,
        step_name,
        source_building,
        destination_building
    ):

        self.segments.append(

            RouteSegment(
                step_name,
                source_building,
                destination_building
            )

        )

    # -----------------------------------------------------

    def optimize(self):

        """
        Remove redundant routes such as:

            FAB -> FAB

        Keep the production step for reporting,
        but skip drawing duplicate travel.
        """

        optimized = []

        for segment in self.segments:

            if segment.source_building == segment.destination_building:
                continue

            optimized.append(segment)

        self.segments = optimized

    # -----------------------------------------------------

    def get_segments(self):

        return self.segments

    # -----------------------------------------------------

    def summary(self):

        print()

        print("Route Planner")
        print()

        for i, seg in enumerate(self.segments, start=1):

            print(
                f"{i:2d}. "
                f"{seg.step_name:<20}"
                f"{seg.source_building.code}"
                " -> "
                f"{seg.destination_building.code}"
            )

        print()
        print(
            f"Total Routed Segments : {len(self.segments)}"
        )
