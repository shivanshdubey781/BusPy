"""
=========================================================
CEP Scale Bar Renderer
Version : 0.4.0
=========================================================
"""

from .base_renderer import BaseRenderer
from engine.renderers.line_style import PLOT, MACHINE as MACHINE_LINE
from engine.renderers.text_style import LEGEND_ITEM
from engine.layout.page_region import PageRegion


class ScaleBarRenderer(BaseRenderer):

    def draw(self, region=None):
        region = region or PageRegion("scalebar", 0, 0, 0, 0)
        x = region.x
        y = region.y + 2
        label_y = region.y + region.height - 2

        segment = region.width / 4.0
        segments = 4

        # Draw Scale Line
        self.svg.add(f"""
<line
x1="{x}"
y1="{y}"
x2="{x + segment * segments}"
y2="{y}"
stroke="{PLOT.color}"
stroke-width="{PLOT.width}"/>
""")

        # Draw Ticks
        for i in range(segments + 1):

            xx = x + i * segment

            self.svg.add(f"""
<line
x1="{xx}"
y1="{y - 2}"
x2="{xx}"
y2="{y + 2}"
stroke="{MACHINE_LINE.color}"
stroke-width="{MACHINE_LINE.width}"/>
""")

        # Labels
        labels = ["0", "20", "40", "60", "80"]

        for i, txt in enumerate(labels):

            xx = x + i * segment

            self.text(
                xx,
                label_y,
                txt,
                size=LEGEND_ITEM.font_size,
                anchor="middle",
                family=LEGEND_ITEM.font_family,
                fill=LEGEND_ITEM.fill,
            )

        # Unit
        self.text(
            x + segment * segments + 8,
            label_y,
            "m",
            size=LEGEND_ITEM.font_size,
            anchor="middle",
            weight="bold",
            family=LEGEND_ITEM.font_family,
            fill=LEGEND_ITEM.fill,
        )
