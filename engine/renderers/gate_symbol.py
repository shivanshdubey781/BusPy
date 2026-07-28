"""=========================================================
Gate Symbol
========================================================="""

from .symbol_library import SymbolBase
from .theme import theme


class GateSymbol(SymbolBase):
    symbol_key = "infrastructure.gate"
    legend_label = "Main Gate"

    def draw(self, svg, x, y, width, height, label=None):
        self._frame(svg, x, y, width, height, style_name="plot", rx=0.2, ry=0.2)
        post_top = y + height * 0.20
        post_bottom = y + height * 0.62
        left_post_x = x + width * 0.24
        right_post_x = x + width * 0.76
        self._line(
            svg,
            left_post_x,
            post_top,
            left_post_x,
            post_bottom,
            stroke=theme.stroke("building"),
            stroke_width=theme.stroke_width("building"),
        )
        self._line(
            svg,
            right_post_x,
            post_top,
            right_post_x,
            post_bottom,
            stroke=theme.stroke("building"),
            stroke_width=theme.stroke_width("building"),
        )
        self._line(
            svg,
            left_post_x,
            post_top,
            right_post_x,
            post_top,
            stroke=theme.stroke("building"),
            stroke_width=theme.stroke_width("building"),
        )
        self._line(
            svg,
            left_post_x,
            post_bottom,
            right_post_x,
            post_bottom,
            stroke=theme.stroke("building"),
            stroke_width=theme.stroke_width("building"),
        )
        self._line(
            svg,
            x + width * 0.30,
            y + height * 0.34,
            x + width * 0.70,
            y + height * 0.34,
            stroke=theme.stroke("road"),
            stroke_width=theme.stroke_width("road"),
        )
        self._label(svg, x + width / 2, y + height * 0.76, width, height, label)
