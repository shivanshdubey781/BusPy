"""
=========================================================
CEP Arrow Renderer
Version : 0.4.0
Package : EP-09 Package-39
=========================================================

Reusable SVG Arrow Renderer

Can be used for:

- Material Flow
- Utility Flow
- AGV Routes
- Conveyor Routes
- Pipe Flow
"""

import math

from engine.renderers.flow_style import MATERIAL
from .base_renderer import BaseRenderer


class ArrowRenderer(BaseRenderer):

    def __init__(self, svg):

        super().__init__(svg)

    # -----------------------------------------------------

    def draw_arrow(
        self,
        x1,
        y1,
        x2,
        y2,
        style=MATERIAL,
        arrow_size=4
    ):

        """
        Draw line with arrowhead.
        """

        # Main Line

        self.svg.add(f"""
<line
x1="{x1:.2f}"
y1="{y1:.2f}"
x2="{x2:.2f}"
y2="{y2:.2f}"
stroke="{style.color}"
stroke-width="{style.width}"
stroke-linecap="round"/>
""")

        angle = math.atan2(
            y2 - y1,
            x2 - x1
        )

        left = angle + math.radians(150)
        right = angle - math.radians(150)

        x3 = x2 + arrow_size * math.cos(left)
        y3 = y2 + arrow_size * math.sin(left)

        x4 = x2 + arrow_size * math.cos(right)
        y4 = y2 + arrow_size * math.sin(right)

        self.svg.add(f"""
<polygon
points="
{x2:.2f},{y2:.2f}
{x3:.2f},{y3:.2f}
{x4:.2f},{y4:.2f}
"
fill="{style.color}"
stroke="{style.color}"
stroke-width="{style.width / 6}"/>
""")

    # -----------------------------------------------------

    def draw_polyline_arrow(
        self,
        points,
        style=MATERIAL
    ):

        """
        Draw an orthogonal route with
        arrowhead on the final segment.
        """

        if len(points) < 2:
            return

        poly = " ".join(
            f"{p.x:.2f},{p.y:.2f}"
            for p in points
        )

        self.svg.add(f"""
<polyline
points="{poly}"
fill="none"
stroke="{style.color}"
stroke-width="{style.width}"
stroke-linejoin="round"
stroke-linecap="round"/>
""")

        p1 = points[-2]
        p2 = points[-1]

        self.draw_arrow(
            p1.x,
            p1.y,
            p2.x,
            p2.y,
            style=style
        )
