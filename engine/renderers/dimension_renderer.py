"""
=========================================================
Dimension Renderer
CEP Version 0.4
=========================================================
"""

from .base_renderer import BaseRenderer
from engine.renderers.dimension_style import COMPACT
from engine.renderers.theme import theme


class DimensionRenderer(BaseRenderer):

    def draw(self, buildings):

        self.svg.add("\n<!-- Dimensions -->\n")

        for building in buildings:
            self.draw_building_dimensions(building)

    # -----------------------------------------------------

    def draw_building_dimensions(self, building):

        style = COMPACT
        text_style = theme.text("dimension")

        x = self.page_x(building.offset_x)
        y = self.page_y(building.offset_y)

        w = self.scale(building.length)
        h = self.scale(building.width)

        offset = style.extension_offset * 3
        tick = style.extension_overrun
        halo_width = style.text_gap + 0.1
        text_fill = text_style.fill

        # ---------- TOP DIMENSION ----------

        dy = y - offset
        label_lift = 1.5

        self.svg.add(f"""

<line
x1="{x:.2f}"
y1="{dy:.2f}"
x2="{x + w:.2f}"
y2="{dy:.2f}"
stroke="{style.line_color}"
stroke-width="{style.line_width}"/>

<line
x1="{x:.2f}"
y1="{dy - tick:.2f}"
x2="{x:.2f}"
y2="{dy + tick:.2f}"
stroke="{style.line_color}"
stroke-width="{style.extension_line_width}"/>

<line
x1="{x + w:.2f}"
y1="{dy - tick:.2f}"
x2="{x + w:.2f}"
y2="{dy + tick:.2f}"
stroke="{style.line_color}"
stroke-width="{style.extension_line_width}"/>

<text
x="{x + w / 2:.2f}"
y="{dy - label_lift:.2f}"
font-size="{text_style.font_size}"
font-family="{text_style.font_family}"
font-weight="{text_style.font_weight}"
text-anchor="middle"
fill="{text_fill}"
stroke="white"
stroke-width="{halo_width}"
paint-order="stroke fill"
dominant-baseline="middle">

{building.length:.0f} m

</text>

""")

        # ---------- LEFT DIMENSION ----------

        dx = x - offset

        self.svg.add(f"""

<line
x1="{dx:.2f}"
y1="{y:.2f}"
x2="{dx:.2f}"
y2="{y + h:.2f}"
stroke="{style.line_color}"
stroke-width="{style.line_width}"/>

<line
x1="{dx - tick:.2f}"
y1="{y:.2f}"
x2="{dx + tick:.2f}"
y2="{y:.2f}"
stroke="{style.line_color}"
stroke-width="{style.extension_line_width}"/>

<line
x1="{dx - tick:.2f}"
y1="{y + h:.2f}"
x2="{dx + tick:.2f}"
y2="{y + h:.2f}"
stroke="{style.line_color}"
stroke-width="{style.extension_line_width}"/>

<text
x="{dx:.2f}"
y="{y + h / 2 - label_lift:.2f}"
font-size="{text_style.font_size}"
font-family="{text_style.font_family}"
font-weight="{text_style.font_weight}"
text-anchor="middle"
fill="{text_fill}"
stroke="white"
stroke-width="{halo_width}"
paint-order="stroke fill"
dominant-baseline="middle"
transform="rotate(-90 {dx:.2f} {y + h / 2:.2f})">

{building.width:.0f} m

</text>

""")
