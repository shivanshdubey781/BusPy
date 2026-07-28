"""
=========================================================
CEP North Arrow Renderer
Version : 0.4.0
=========================================================
"""

from .base_renderer import BaseRenderer
from engine.renderers.line_style import PLOT, DIMENSION
from engine.renderers.text_style import NORTH
from engine.layout.page_region import PageRegion


class NorthArrowRenderer(BaseRenderer):

    def draw(self, region=None):
        region = region or PageRegion("north", 0, 0, 0, 0)
        x = region.center_x
        y = region.y + region.height * 0.38

        # North Text
        self.text(
            x,
            y,
            "N",
            size=NORTH.font_size,
            anchor=NORTH.anchor,
            weight=NORTH.font_weight,
            family=NORTH.font_family,
            fill=NORTH.fill,
        )

        # Arrow Shaft
        self.svg.add(f"""
<line
x1="{x}"
y1="{y + 5}"
x2="{x}"
y2="{y + region.height * 0.58}"
stroke="{PLOT.color}"
stroke-width="{PLOT.width}"/>
""")

        # Arrow Head
        self.svg.add(f"""
<polygon
points="
{x},{y + 2}
{x - 4},{y + 10}
{x + 4},{y + 10}
"
fill="{PLOT.color}"/>
""")

        # Direction Circle
        self.svg.add(f"""
<circle
cx="{x}"
cy="{y + 16}"
r="8"
fill="none"
stroke="{DIMENSION.color}"
stroke-width="{DIMENSION.width}"/>
""")
