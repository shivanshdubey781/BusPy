"""
=========================================================
CEP Path Builder
Version : 0.4.0
Package : EP-08 Package-38
=========================================================

Converts orthogonal routing points into SVG paths.
"""

from typing import List
from .orthogonal_router import RoutePoint


class PathBuilder:

    # -----------------------------------------------------

    def build_polyline(self, points: List[RoutePoint]):

        """
        Convert RoutePoint list into SVG polyline string.

        Example:

        100,100 200,100 200,250 300,250
        """

        return " ".join(
            f"{p.x:.2f},{p.y:.2f}"
            for p in points
        )

    # -----------------------------------------------------

    def build_svg(self,
                  points: List[RoutePoint],
                  stroke="#0033FF",
                  width=1.5):

        polyline = self.build_polyline(points)

        return f"""
<polyline
points="{polyline}"
fill="none"
stroke="{stroke}"
stroke-width="{width}"
stroke-linejoin="round"
stroke-linecap="round"/>
"""
