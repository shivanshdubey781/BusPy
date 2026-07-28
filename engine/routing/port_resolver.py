"""
=========================================================
CEP Building Port Resolver
Version : 0.4.0
Package : EP-08 Package-38
=========================================================

Determines the best connection port on a building.

The resolver is geometry-only.
It contains no SVG drawing code.
"""

from dataclasses import dataclass


# ---------------------------------------------------------
# Port
# ---------------------------------------------------------

@dataclass
class Port:

    x: float
    y: float
    side: str


# ---------------------------------------------------------
# Port Resolver
# ---------------------------------------------------------

class PortResolver:

    # -----------------------------------------------------

    def get_ports(self, building):

        """
        Returns all available ports.

        building must expose:

            page_x
            page_y
            page_width
            page_height
        """

        x = building.page_x
        y = building.page_y

        w = building.page_width
        h = building.page_height

        return {

            "LEFT":
                Port(
                    x,
                    y + h / 2,
                    "LEFT"
                ),

            "RIGHT":
                Port(
                    x + w,
                    y + h / 2,
                    "RIGHT"
                ),

            "TOP":
                Port(
                    x + w / 2,
                    y,
                    "TOP"
                ),

            "BOTTOM":
                Port(
                    x + w / 2,
                    y + h,
                    "BOTTOM"
                )

        }

    # -----------------------------------------------------

    def resolve(self, source, destination):

        """
        Returns the best source port
        and destination port.
        """

        source_ports = self.get_ports(source)
        dest_ports = self.get_ports(destination)

        sx = source.page_x + source.page_width / 2
        sy = source.page_y + source.page_height / 2

        dx = destination.page_x + destination.page_width / 2
        dy = destination.page_y + destination.page_height / 2

        delta_x = dx - sx
        delta_y = dy - sy

        # Mostly horizontal

        if abs(delta_x) >= abs(delta_y):

            if delta_x >= 0:

                return (
                    source_ports["RIGHT"],
                    dest_ports["LEFT"]
                )

            else:

                return (
                    source_ports["LEFT"],
                    dest_ports["RIGHT"]
                )

        # Mostly vertical

        else:

            if delta_y >= 0:

                return (
                    source_ports["BOTTOM"],
                    dest_ports["TOP"]
                )

            else:

                return (
                    source_ports["TOP"],
                    dest_ports["BOTTOM"]
                )
