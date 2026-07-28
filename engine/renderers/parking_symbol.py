"""=========================================================
Parking Symbol
========================================================="""

from .symbol_library import SymbolBase
from .theme import theme


class ParkingSymbol(SymbolBase):
    symbol_key = "infrastructure.parking"
    legend_label = "Parking"

    def draw(self, svg, x, y, width, height, label=None):
        self._frame(svg, x, y, width, height, style_name="parking", rx=0.3, ry=0.3)

        lane_x = x + width * 0.25
        lane_y = y + height * 0.18
        lane_w = width * 0.50
        lane_h = height * 0.44
        self._rect(
            svg,
            lane_x,
            lane_y,
            lane_w,
            lane_h,
            fill="none",
            stroke=theme.stroke("parking"),
            stroke_width=theme.stroke_width("parking"),
        )
        self._line(
            svg,
            lane_x + lane_w * 0.5,
            lane_y,
            lane_x + lane_w * 0.5,
            lane_y + lane_h,
            stroke=theme.stroke("parking"),
            stroke_width=theme.stroke_width("parking"),
        )
        self._label(
            svg,
            x + width * 0.5,
            y + height * 0.40,
            width,
            height,
            "P",
        )
        self._label(svg, x + width / 2, y + height * 0.72, width, height, label)
