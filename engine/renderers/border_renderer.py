"""=========================================================
Module  : Border Renderer
File    : border_renderer.py
Version : 0.0.19
========================================================="""

from engine.renderers.line_style import PLOT
from engine.layout.page_region import PageRegion


class BorderRenderer:
    def render(self, border_area=None, frame_area=None):
        border_area = border_area or PageRegion("border", 0, 0, 0, 0)
        frame_area = frame_area or PageRegion("frame", 0, 0, 0, 0)
        return f"""    <!-- Drawing Border -->
    <rect
        x="{border_area.x}"
        y="{border_area.y}"
        width="{border_area.width}"
        height="{border_area.height}"
        fill="none"
        stroke="{PLOT.color}"
        stroke-width="{PLOT.width}"/>
    <!-- Drawing Frame -->
    <rect
        x="{frame_area.x}"
        y="{frame_area.y}"
        width="{frame_area.width}"
        height="{frame_area.height}"
        fill="none"
        stroke="{PLOT.color}"
        stroke-width="{PLOT.width}"/>"""
