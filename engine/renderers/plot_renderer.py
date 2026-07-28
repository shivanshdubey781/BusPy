"""=========================================================
Module  : Plot Renderer
File    : plot_renderer.py
Version : 0.0.24
========================================================="""

from .base_renderer import BaseRenderer
from core.style_manager import style_manager
from engine.renderers.text_style import BUILDING_NAME, LEGEND_ITEM


class PlotRenderer(BaseRenderer):
    def draw(self, plot):
        x = self.page_x(0)
        y = self.page_y(0)

        width = self.scale(plot.length_m)
        height = self.scale(plot.width_m)

        style = style_manager.get("plot")

        self.svg.add(f"""    <!-- Plot -->
    <rect
        x="{x}"
        y="{y}"
        width="{width}"
        height="{height}"
        fill="{style['fill']}"
        stroke="{style['stroke']}"
        stroke-width="{style['stroke_width']}"/>
    """)

        self.text(
            x + 5,
            y + 10,
            f"Plot {plot.plot_number}",
            size=BUILDING_NAME.font_size,
            anchor="start",
            family=BUILDING_NAME.font_family,
            fill=BUILDING_NAME.fill,
        )

        self.text(
            x,
            y - 3,
            f"{plot.length_m:.1f} m",
            size=LEGEND_ITEM.font_size,
            anchor="start",
            family=LEGEND_ITEM.font_family,
            fill=LEGEND_ITEM.fill,
        )

        self.text(
            x + width + 3,
            y + height / 2,
            f"{plot.width_m:.1f} m",
            size=LEGEND_ITEM.font_size,
            anchor="start",
            family=LEGEND_ITEM.font_family,
            fill=LEGEND_ITEM.fill,
        )
