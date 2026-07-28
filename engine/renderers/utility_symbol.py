"""=========================================================
Utility Symbol Set
========================================================="""

from .symbol_library import SymbolBase
from .theme import theme


class _UtilitySymbol(SymbolBase):
    frame_style = "utility"
    label_style = "utility"

    def _base(self, svg, x, y, width, height, label, *, icon_builder):
        self._frame(svg, x, y, width, height, style_name=self.frame_style, rx=0.4, ry=0.4)
        icon_x = x + width * 0.08
        icon_y = y + height * 0.08
        icon_w = width * 0.84
        icon_h = height * 0.52
        icon_builder(svg, icon_x, icon_y, icon_w, icon_h)
        self._label(
            svg,
            x + width / 2,
            y + height * 0.78,
            width,
            height,
            label,
            style_name=self.label_style,
        )


class GenericUtilitySymbol(_UtilitySymbol):
    symbol_key = "utility.generic"
    legend_label = "Utility"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            self._circle(
                svg_obj,
                ix + iw * 0.40,
                iy + ih * 0.34,
                min(iw, ih) * 0.10,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.22,
                iy + ih * 0.34,
                ix + iw * 0.58,
                iy + ih * 0.34,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.58,
                iy + ih * 0.34,
                ix + iw * 0.76,
                iy + ih * 0.22,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.58,
                iy + ih * 0.34,
                ix + iw * 0.76,
                iy + ih * 0.46,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class ElectricalSubstationSymbol(_UtilitySymbol):
    symbol_key = "utility.electrical_substation"
    legend_label = "Electrical Substation"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            bolt = (
                f"{ix + iw * 0.48:.3f},{iy + ih * 0.16:.3f} "
                f"{ix + iw * 0.38:.3f},{iy + ih * 0.44:.3f} "
                f"{ix + iw * 0.52:.3f},{iy + ih * 0.44:.3f} "
                f"{ix + iw * 0.42:.3f},{iy + ih * 0.72:.3f} "
                f"{ix + iw * 0.60:.3f},{iy + ih * 0.40:.3f} "
                f"{ix + iw * 0.46:.3f},{iy + ih * 0.40:.3f}"
            )
            self._polygon(
                svg_obj,
                bolt,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._rect(
                svg_obj,
                ix + iw * 0.18,
                iy + ih * 0.24,
                iw * 0.20,
                ih * 0.24,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._rect(
                svg_obj,
                ix + iw * 0.62,
                iy + ih * 0.24,
                iw * 0.20,
                ih * 0.24,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class DGSetSymbol(_UtilitySymbol):
    symbol_key = "utility.dg_set"
    legend_label = "DG Set"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            self._circle(
                svg_obj,
                ix + iw * 0.38,
                iy + ih * 0.35,
                min(iw, ih) * 0.11,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.52,
                iy + ih * 0.18,
                ix + iw * 0.72,
                iy + ih * 0.18,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.72,
                iy + ih * 0.18,
                ix + iw * 0.72,
                iy + ih * 0.30,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.28,
                iy + ih * 0.50,
                ix + iw * 0.72,
                iy + ih * 0.50,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class AirCompressorSymbol(_UtilitySymbol):
    symbol_key = "utility.air_compressor"
    legend_label = "Air Compressor"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            center_x = ix + iw * 0.42
            center_y = iy + ih * 0.36
            r = min(iw, ih) * 0.12
            self._circle(
                svg_obj,
                center_x,
                center_y,
                r,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                center_x + r,
                center_y,
                ix + iw * 0.74,
                center_y - ih * 0.08,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                center_x + r * 0.2,
                center_y - r,
                center_x + r * 0.2,
                iy + ih * 0.58,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.64,
                iy + ih * 0.58,
                ix + iw * 0.74,
                iy + ih * 0.58,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class FirePumpSymbol(_UtilitySymbol):
    symbol_key = "utility.fire_pump"
    legend_label = "Fire Pump"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            self._circle(
                svg_obj,
                ix + iw * 0.40,
                iy + ih * 0.34,
                min(iw, ih) * 0.12,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            drop = (
                f"{ix + iw * 0.56:.3f},{iy + ih * 0.18:.3f} "
                f"{ix + iw * 0.64:.3f},{iy + ih * 0.34:.3f} "
                f"{ix + iw * 0.56:.3f},{iy + ih * 0.48:.3f} "
                f"{ix + iw * 0.48:.3f},{iy + ih * 0.34:.3f}"
            )
            self._polygon(
                svg_obj,
                drop,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.20,
                iy + ih * 0.58,
                ix + iw * 0.72,
                iy + ih * 0.58,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class WaterTankSymbol(_UtilitySymbol):
    symbol_key = "utility.water_tank"
    legend_label = "Water Tank"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            tank_x = ix + iw * 0.28
            tank_y = iy + ih * 0.20
            tank_w = iw * 0.36
            tank_h = ih * 0.34
            self._rect(
                svg_obj,
                tank_x,
                tank_y,
                tank_w,
                tank_h,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                tank_x,
                tank_y + tank_h * 0.5,
                tank_x + tank_w,
                tank_y + tank_h * 0.5,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                tank_x + tank_w * 0.5,
                tank_y + tank_h,
                tank_x + tank_w * 0.5,
                iy + ih * 0.58,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                tank_x + tank_w * 0.2,
                iy + ih * 0.58,
                tank_x + tank_w * 0.8,
                iy + ih * 0.58,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class ETPSymbol(_UtilitySymbol):
    symbol_key = "utility.etp"
    legend_label = "ETP"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            self._rect(
                svg_obj,
                ix + iw * 0.16,
                iy + ih * 0.22,
                iw * 0.24,
                ih * 0.28,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._rect(
                svg_obj,
                ix + iw * 0.46,
                iy + ih * 0.22,
                iw * 0.24,
                ih * 0.28,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.28,
                iy + ih * 0.50,
                ix + iw * 0.58,
                iy + ih * 0.50,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.30,
                iy + ih * 0.58,
                ix + iw * 0.54,
                iy + ih * 0.58,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class STPSymbol(_UtilitySymbol):
    symbol_key = "utility.stp"
    legend_label = "STP"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            self._circle(
                svg_obj,
                ix + iw * 0.34,
                iy + ih * 0.30,
                min(iw, ih) * 0.08,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._circle(
                svg_obj,
                ix + iw * 0.56,
                iy + ih * 0.34,
                min(iw, ih) * 0.05,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._circle(
                svg_obj,
                ix + iw * 0.46,
                iy + ih * 0.42,
                min(iw, ih) * 0.04,
                fill="none",
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.22,
                iy + ih * 0.54,
                ix + iw * 0.74,
                iy + ih * 0.54,
                stroke=theme.stroke("utility"),
                stroke_width=theme.stroke_width("utility"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)
