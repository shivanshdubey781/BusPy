"""
=========================================================
CEP Collision Engine
Version : 0.4.0
Package : EP-09 Package-39
=========================================================

Collision avoidance engine for engineering routes.

Version 1.0

- Bounding-box based
- Deterministic
- Lightweight
- Reusable

Future Versions

- Obstacle routing
- Polyline rerouting
- Label avoidance
- Dynamic clearance
"""

from dataclasses import dataclass
from typing import List


# ---------------------------------------------------------
# Obstacle
# ---------------------------------------------------------

@dataclass
class Obstacle:
    """
    Rectangular obstacle.

    Coordinates are in page (SVG) units.
    """

    x: float
    y: float
    width: float
    height: float


# ---------------------------------------------------------
# Collision Engine
# ---------------------------------------------------------

class CollisionEngine:

    def __init__(self, clearance: float = 4.0):

        self.clearance = clearance

    # -----------------------------------------------------

    def point_inside(self, x, y, obstacle):

        return (

            obstacle.x <= x <= obstacle.x + obstacle.width

            and

            obstacle.y <= y <= obstacle.y + obstacle.height

        )

    # -----------------------------------------------------

    def move_outside(self, x, y, obstacle):

        """
        Push a point outside an obstacle.

        Version 1:
            Simple deterministic push.
        """

        c = self.clearance

        left = abs(x - obstacle.x)
        right = abs((obstacle.x + obstacle.width) - x)
        top = abs(y - obstacle.y)
        bottom = abs((obstacle.y + obstacle.height) - y)

        minimum = min(left, right, top, bottom)

        if minimum == left:
            x = obstacle.x - c

        elif minimum == right:
            x = obstacle.x + obstacle.width + c

        elif minimum == top:
            y = obstacle.y - c

        else:
            y = obstacle.y + obstacle.height + c

        return x, y

    # -----------------------------------------------------

    def adjust(self, points, obstacles: List[Obstacle]):

        """
        Adjust route points to avoid obstacles.

        Parameters
        ----------
        points:
            List of routing points.

        obstacles:
            List of Obstacle objects.

        Returns
        -------
        Updated list of points.
        """

        if not obstacles:
            return points

        for point in points:

            for obstacle in obstacles:

                if self.point_inside(
                    point.x,
                    point.y,
                    obstacle
                ):

                    point.x, point.y = self.move_outside(
                        point.x,
                        point.y,
                        obstacle
                    )

        return points
