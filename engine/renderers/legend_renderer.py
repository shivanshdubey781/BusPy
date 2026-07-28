"""
=========================================================
CEP Legend Renderer
Version : 0.4.0
=========================================================
"""

from .base_renderer import BaseRenderer
from engine.renderers.symbol_library import symbol_library
from engine.renderers.theme import theme
from engine.renderers.line_style import PLOT
from engine.layout.page_region import PageRegion


class LegendRenderer(BaseRenderer):

    def draw(self, region=None):
        region = region or PageRegion("legend", 0, 0, 0, 0)
        x = region.x
        y = region.y
        w = region.width
        h = region.height
        title_style = theme.text("legend_title")
        item_style = theme.text("legend_item")
        title_size = round(title_style.font_size * 0.85, 1)

        # Box
        items = symbol_library.used_symbols(self.svg)
        columns = 2 if len(items) > 8 else 1
        rows = max(1, (len(items) + columns - 1) // columns)
        h = max(h, 16 + rows * 7)

        self.svg.add(f"""
<rect
x="{x}"
y="{y}"
width="{w}"
height="{h}"
fill="white"
stroke="{PLOT.color}"
stroke-width="{PLOT.width}"/>
""")

        # Title
        self.text(
            x + w / 2,
            y + 5.5,
            "LEGEND",
            size=title_size,
            anchor=title_style.anchor,
            weight=title_style.font_weight,
            family=title_style.font_family,
            fill=title_style.fill,
        )

        if not items:
            self.text(
                x + w / 2,
                y + h / 2,
                "No symbols used",
                size=item_style.font_size,
                anchor="middle",
                family=item_style.font_family,
                fill=item_style.fill,
            )
            return

        placements = symbol_library.legend_layout(self.svg, x, y, w, items)
        preview_w = 8
        preview_h = 6
        label_offset = 13

        for symbol, placement in placements:
            preview_x = placement.x
            preview_y = placement.y - preview_h / 2
            symbol.draw(
                self.svg,
                preview_x,
                preview_y,
                preview_w,
                preview_h,
                None,
            )
            self.text(
                preview_x + label_offset,
                placement.y,
                symbol.legend_label,
                size=item_style.font_size,
                anchor="start",
                family=item_style.font_family,
                fill=item_style.fill,
            )
