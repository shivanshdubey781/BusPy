"""
=========================================================
CEP Spatial Resolver
Version : 0.4.0
Package : EP-08 Package-38
=========================================================

Generic spatial connection resolver.

This module determines the best connection points
between any two rectangular engineering objects.

Supported:
    Buildings
    Departments
    Machines
    Warehouses
    Utilities
    Future AGV Nodes
"""

from dataclasses import dataclass
from math import hypot


# ---------------------------------------------------------

@dataclass
class ConnectionPoint:

    x: float
    y: float
    side: str


# ---------------------------------------------------------

class SpatialResolver:

    def __init__(self, clearance=3.0):

        # visual clearance from object boundary
        self.clearance = clearance

    # -----------------------------------------------------

    def connection_points(self, obj):

        x = obj.page_x
        y = obj.page_y

        w = obj.page_width
        h = obj.page_height

        c = self.clearance

        return [

            ConnectionPoint(
                x + w / 2,
                y - c,
                "TOP"
            ),

            ConnectionPoint(
                x + w + c,
                y + h / 2,
                "RIGHT"
            ),

            ConnectionPoint(
                x + w / 2,
                y + h + c,
                "BOTTOM"
            ),

            ConnectionPoint(
                x - c,
                y + h / 2,
                "LEFT"
            )

        ]

    # -----------------------------------------------------

    def resolve(self, source, destination):

        """
        Returns

            source_connection,
            destination_connection

        using shortest connection.
        """

        source_points = self.connection_points(source)
        dest_points = self.connection_points(destination)

        best = None
        distance = 1e20

        for s in source_points:

            for d in dest_points:

                value = hypot(
                    d.x - s.x,
                    d.y - s.y
                )

                if value < distance:

                    distance = value
                    best = (s, d)

        return best
