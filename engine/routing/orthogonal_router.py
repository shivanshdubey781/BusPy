"""
=========================================================
CEP Orthogonal Router
Version : 0.4.0
Package : EP-08 Package-38
=========================================================

Generates orthogonal (90°) routing paths between two points.
"""

from dataclasses import dataclass
from typing import List


# ---------------------------------------------------------
# Route Point
# ---------------------------------------------------------

@dataclass
class RoutePoint:
    x: float
    y: float


# ---------------------------------------------------------
# Orthogonal Router
# ---------------------------------------------------------

class OrthogonalRouter:

    def __init__(self, offset=12):
        self.offset = offset

    # -----------------------------------------------------

    def route(self, start_x, start_y, end_x, end_y):

        """
        Generate an orthogonal route.

        Returns:
            List[RoutePoint]
        """

        points = []

        # Start
        points.append(RoutePoint(start_x, start_y))

        dx = abs(end_x - start_x)
        dy = abs(end_y - start_y)

        # Horizontal first
        if dx >= dy:

            mid_x = (start_x + end_x) / 2

            points.append(RoutePoint(mid_x, start_y))
            points.append(RoutePoint(mid_x, end_y))

        # Vertical first
        else:

            mid_y = (start_y + end_y) / 2

            points.append(RoutePoint(start_x, mid_y))
            points.append(RoutePoint(end_x, mid_y))

        # End
        points.append(RoutePoint(end_x, end_y))

        return points

    # -----------------------------------------------------

    def polyline(self, points):

        """
        Convert route points into SVG polyline string.
        """

        return " ".join(
            f"{p.x:.2f},{p.y:.2f}"
            for p in points
        )
