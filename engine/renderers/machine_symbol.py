"""=========================================================
Machine Symbol Set
========================================================="""

from .symbol_library import SymbolBase
from .theme import theme


class _MachineSymbol(SymbolBase):
    frame_style = "machine"
    label_style = "machine"

    def _base(self, svg, x, y, width, height, label, *, icon_builder):
        self._frame(svg, x, y, width, height, style_name=self.frame_style, rx=0.7, ry=0.7)
        icon_x = x + width * 0.08
        icon_y = y + height * 0.08
        icon_w = width * 0.84
        icon_h = height * 0.52
        icon_builder(svg, icon_x, icon_y, icon_w, icon_h)
        label_box = height * 0.78
        self._label(
            svg,
            x + width / 2,
            y + label_box,
            width,
            height,
            label,
            style_name=self.label_style,
        )

    def _inner_box(self, x, y, width, height):
        return (
            x + width * 0.12,
            y + height * 0.12,
            width * 0.76,
            height * 0.44,
        )


class GenericMachineSymbol(_MachineSymbol):
    symbol_key = "machine.generic"
    legend_label = "Machine"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            left = ix + iw * 0.18
            top = iy + ih * 0.20
            body_w = iw * 0.64
            body_h = ih * 0.34
            self._rect(
                svg_obj,
                left,
                top,
                body_w,
                body_h,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
                rx=0.4,
                ry=0.4,
            )
            self._line(
                svg_obj,
                left,
                top + body_h * 0.5,
                left + body_w,
                top + body_h * 0.5,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._circle(
                svg_obj,
                x + width * 0.5,
                y + height * 0.42,
                min(width, height) * 0.08,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class CncPlasmaSymbol(_MachineSymbol):
    symbol_key = "machine.cnc_plasma"
    legend_label = "CNC Plasma"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            cx = ix + iw * 0.5
            cy = iy + ih * 0.30
            radius = min(iw, ih) * 0.11
            self._circle(
                svg_obj,
                cx,
                cy,
                radius,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                cx - radius * 1.4,
                cy,
                cx + radius * 1.4,
                cy,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                cx,
                cy - radius * 1.4,
                cx,
                cy + radius * 1.4,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            spark = (
                f"{cx - radius * 2.4:.3f},{cy + radius * 0.3:.3f} "
                f"{cx - radius * 1.6:.3f},{cy - radius * 0.6:.3f} "
                f"{cx - radius * 0.7:.3f},{cy + radius * 0.3:.3f}"
            )
            self._polygon(
                svg_obj,
                spark,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            bed_y = iy + ih * 0.46
            self._line(
                svg_obj,
                ix + iw * 0.18,
                bed_y,
                ix + iw * 0.82,
                bed_y,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class PressBrakeSymbol(_MachineSymbol):
    symbol_key = "machine.press_brake"
    legend_label = "Press Brake"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            base_y = iy + ih * 0.44
            top_y = iy + ih * 0.18
            self._line(
                svg_obj,
                ix + iw * 0.12,
                top_y,
                ix + iw * 0.88,
                top_y,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._rect(
                svg_obj,
                ix + iw * 0.22,
                base_y,
                iw * 0.56,
                ih * 0.10,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._rect(
                svg_obj,
                ix + iw * 0.30,
                top_y,
                iw * 0.40,
                ih * 0.10,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.50,
                top_y + ih * 0.10,
                ix + iw * 0.50,
                base_y,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class WeldingCellSymbol(_MachineSymbol):
    symbol_key = "machine.welding_cell"
    legend_label = "Welding Cell"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            seam_y = iy + ih * 0.34
            self._line(
                svg_obj,
                ix + iw * 0.20,
                seam_y + ih * 0.08,
                ix + iw * 0.42,
                seam_y - ih * 0.03,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.42,
                seam_y - ih * 0.03,
                ix + iw * 0.64,
                seam_y + ih * 0.08,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.52,
                iy + ih * 0.18,
                ix + iw * 0.68,
                iy + ih * 0.24,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._circle(
                svg_obj,
                ix + iw * 0.76,
                iy + ih * 0.22,
                min(iw, ih) * 0.045,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.74,
                iy + ih * 0.24,
                ix + iw * 0.63,
                iy + ih * 0.34,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class AssemblyJigSymbol(_MachineSymbol):
    symbol_key = "machine.assembly_jig"
    legend_label = "Assembly Jig"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            self._rect(
                svg_obj,
                ix + iw * 0.18,
                iy + ih * 0.18,
                iw * 0.64,
                ih * 0.10,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._rect(
                svg_obj,
                ix + iw * 0.24,
                iy + ih * 0.28,
                iw * 0.52,
                ih * 0.14,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.26,
                iy + ih * 0.50,
                ix + iw * 0.74,
                iy + ih * 0.50,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.34,
                iy + ih * 0.34,
                ix + iw * 0.34,
                iy + ih * 0.50,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.66,
                iy + ih * 0.34,
                ix + iw * 0.66,
                iy + ih * 0.50,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class PaintBoothSymbol(_MachineSymbol):
    symbol_key = "machine.paint_booth"
    legend_label = "Paint Booth"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            booth_y = iy + ih * 0.20
            booth_h = ih * 0.28
            self._rect(
                svg_obj,
                ix + iw * 0.18,
                booth_y,
                iw * 0.54,
                booth_h,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            spray_x = ix + iw * 0.74
            spray_y = iy + ih * 0.18
            self._line(
                svg_obj,
                spray_x,
                spray_y,
                ix + iw * 0.58,
                booth_y + booth_h * 0.5,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                spray_x,
                spray_y + ih * 0.08,
                ix + iw * 0.58,
                booth_y + booth_h * 0.3,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                spray_x,
                spray_y + ih * 0.16,
                ix + iw * 0.58,
                booth_y + booth_h * 0.7,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.30,
                iy + ih * 0.54,
                ix + iw * 0.70,
                iy + ih * 0.54,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class InspectionStationSymbol(_MachineSymbol):
    symbol_key = "machine.inspection_station"
    legend_label = "Inspection Station"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            lens_r = min(iw, ih) * 0.12
            cx = ix + iw * 0.42
            cy = iy + ih * 0.28
            self._circle(
                svg_obj,
                cx,
                cy,
                lens_r,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                cx + lens_r * 0.8,
                cy + lens_r * 0.8,
                ix + iw * 0.72,
                iy + ih * 0.50,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.20,
                iy + ih * 0.50,
                ix + iw * 0.62,
                iy + ih * 0.50,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.26,
                iy + ih * 0.60,
                ix + iw * 0.72,
                iy + ih * 0.60,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)


class MaterialHandlingSymbol(_MachineSymbol):
    symbol_key = "machine.material_handling"
    legend_label = "Material Handling"

    def draw(self, svg, x, y, width, height, label=None):
        def icon(svg_obj, ix, iy, iw, ih):
            mast_x = ix + iw * 0.28
            mast_y = iy + ih * 0.18
            mast_h = ih * 0.36
            self._line(
                svg_obj,
                mast_x,
                mast_y,
                mast_x,
                mast_y + mast_h,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                mast_x,
                mast_y,
                ix + iw * 0.72,
                mast_y,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.72,
                mast_y,
                ix + iw * 0.72,
                iy + ih * 0.34,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            hook = (
                f"{ix + iw * 0.70:.3f},{iy + ih * 0.34:.3f} "
                f"{ix + iw * 0.76:.3f},{iy + ih * 0.34:.3f} "
                f"{ix + iw * 0.73:.3f},{iy + ih * 0.44:.3f}"
            )
            self._polygon(
                svg_obj,
                hook,
                fill="none",
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )
            self._line(
                svg_obj,
                ix + iw * 0.18,
                iy + ih * 0.54,
                ix + iw * 0.82,
                iy + ih * 0.54,
                stroke=theme.stroke("machine"),
                stroke_width=theme.stroke_width("machine"),
            )

        self._base(svg, x, y, width, height, label, icon_builder=icon)
