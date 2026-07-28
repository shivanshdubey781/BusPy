"""=========================================================
Road Symbol
========================================================="""

from .symbol_library import SymbolBase
from .theme import theme


class RoadSymbol(SymbolBase):
    symbol_key = "infrastructure.road"
    legend_label = "Road"

    def draw(self, svg, x, y, width, height, label=None):
        self._frame(svg, x, y, width, height, style_name="road", rx=0.2, ry=0.2)
        self._line(
            svg,
            x + width * 0.12,
            y + height * 0.5,
            x + width * 0.88,
            y + height * 0.5,
            stroke=theme.stroke("road"),
            stroke_width=theme.stroke_width("road"),
            stroke_dasharray=theme.line("center").dasharray,
        )
        self._line(
            svg,
            x + width * 0.22,
            y + height * 0.34,
            x + width * 0.78,
            y + height * 0.34,
            stroke=theme.stroke("center"),
            stroke_width=theme.line("center").width,
            stroke_dasharray=theme.line("center").dasharray,
        )
        self._line(
            svg,
            x + width * 0.22,
            y + height * 0.66,
            x + width * 0.78,
            y + height * 0.66,
            stroke=theme.stroke("center"),
            stroke_width=theme.line("center").width,
            stroke_dasharray=theme.line("center").dasharray,
        )
        self._label(svg, x + width / 2, y + height * 0.76, width, height, label)
