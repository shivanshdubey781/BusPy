"""=========================================================
Module  : Engineering Symbol Library
File    : symbol_library.py
Version : 0.1.0
========================================================="""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from html import escape
from math import ceil

from .theme import theme


@dataclass(frozen=True)
class SymbolPlacement:
    x: float
    y: float
    width: float
    height: float


class SymbolBase:
    """Common SVG helper interface for engineering symbols."""

    symbol_key = "symbol"
    legend_label = "Symbol"
    category = "symbol"

    def draw(self, svg, x, y, width, height, label=None):
        raise NotImplementedError

    def _line_style(self, name: str):
        return theme.line(name)

    def _text_style(self, name: str):
        return theme.text(name)

    def _add(self, svg, fragment: str):
        svg.add(fragment)

    def _attrs(self, **attrs):
        parts = []
        for key, value in attrs.items():
            if value is None:
                continue
            parts.append(f'{key.replace("_", "-")}="{value}"')
        return " ".join(parts)

    def _rect(self, svg, x, y, width, height, **attrs):
        self._add(
            svg,
            f'<rect x="{x:.3f}" y="{y:.3f}" width="{width:.3f}" '
            f'height="{height:.3f}" {self._attrs(**attrs)}/>',
        )

    def _line(self, svg, x1, y1, x2, y2, **attrs):
        self._add(
            svg,
            f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" '
            f'y2="{y2:.3f}" {self._attrs(**attrs)}/>',
        )

    def _circle(self, svg, cx, cy, r, **attrs):
        self._add(
            svg,
            f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{r:.3f}" '
            f'{self._attrs(**attrs)}/>',
        )

    def _polygon(self, svg, points, **attrs):
        self._add(
            svg,
            f'<polygon points="{points}" {self._attrs(**attrs)}/>',
        )

    def _path(self, svg, d, **attrs):
        self._add(
            svg,
            f'<path d="{d}" {self._attrs(**attrs)}/>',
        )

    def _text(self, svg, x, y, value, *, style=None, anchor="middle"):
        if value in (None, ""):
            return

        style = style or self._text_style("symbol")
        lines = str(value).splitlines() or [""]
        attrs = [
            f'x="{x:.3f}"',
            f'y="{y:.3f}"',
            f'font-size="{style.font_size}"',
            f'font-family="{style.font_family}"',
            f'text-anchor="{anchor}"',
        ]

        if style.font_weight:
            attrs.append(f'font-weight="{style.font_weight}"')

        if style.fill:
            attrs.append(f'fill="{style.fill}"')

        if len(lines) == 1:
            attrs.append('dominant-baseline="middle"')
            self._add(svg, f'<text {" ".join(attrs)}>{escape(lines[0])}</text>')
            return

        line_gap = float(style.font_size) * 1.15
        parts = [f'<text {" ".join(attrs)}>']
        for index, line in enumerate(lines):
            dy = 0 if index == 0 else line_gap
            parts.append(f'<tspan x="{x:.3f}" dy="{dy:.3f}">{escape(line)}</tspan>')
        parts.append("</text>")
        self._add(svg, "".join(parts))

    def _frame(self, svg, x, y, width, height, *, style_name: str, rx=0.0, ry=0.0):
        line = self._line_style(style_name)
        self._rect(
            svg,
            x,
            y,
            width,
            height,
            fill=theme.fill(style_name),
            stroke=line.color,
            stroke_width=line.width,
            rx=rx,
            ry=ry,
        )

    def _label(self, svg, x, y, width, height, label, *, style_name="symbol"):
        if label in (None, ""):
            return

        style = self._text_style(style_name)
        size = min(style.font_size, max(2.6, height * 0.24))
        attrs = [
            f'x="{x:.3f}"',
            f'y="{y:.3f}"',
            f'font-size="{size:.3f}"',
            f'font-family="{style.font_family}"',
            'text-anchor="middle"',
            'dominant-baseline="middle"',
        ]
        if style.font_weight:
            attrs.append(f'font-weight="{style.font_weight}"')
        if style.fill:
            attrs.append(f'fill="{style.fill}"')
        self._add(svg, f'<text {" ".join(attrs)}>{escape(str(label))}</text>')


class SymbolLibrary:
    """Resolves symbols and tracks the ones used in the current SVG."""

    _USAGE_ATTR = "_cep_symbol_usage"

    def __init__(self):
        from .gate_symbol import GateSymbol
        from .machine_symbol import (
            AssemblyJigSymbol,
            CncPlasmaSymbol,
            GenericMachineSymbol,
            InspectionStationSymbol,
            MaterialHandlingSymbol,
            PaintBoothSymbol,
            PressBrakeSymbol,
            WeldingCellSymbol,
        )
        from .parking_symbol import ParkingSymbol
        from .road_symbol import RoadSymbol
        from .utility_symbol import (
            AirCompressorSymbol,
            DGSetSymbol,
            ElectricalSubstationSymbol,
            ETPSymbol,
            FirePumpSymbol,
            GenericUtilitySymbol,
            STPSymbol,
            WaterTankSymbol,
        )

        self.machine_symbols = [
            (("cnc", "plasma", "laser"), CncPlasmaSymbol()),
            (("press", "brake", "forming"), PressBrakeSymbol()),
            (("weld",), WeldingCellSymbol()),
            (("jig", "fixture", "assembly"), AssemblyJigSymbol()),
            (("paint", "booth", "coating"), PaintBoothSymbol()),
            (("inspect", "inspection", "qc", "qa"), InspectionStationSymbol()),
            (("handling", "material", "crane", "conveyor"), MaterialHandlingSymbol()),
        ]
        self.default_machine = GenericMachineSymbol()

        self.utility_symbols = [
            (("substation", "electrical"), ElectricalSubstationSymbol()),
            (("dg", "diesel", "generator", "backup"), DGSetSymbol()),
            (("compressor", "air"), AirCompressorSymbol()),
            (("fire", "pump"), FirePumpSymbol()),
            (("tank", "water"), WaterTankSymbol()),
            (("etp",), ETPSymbol()),
            (("stp",), STPSymbol()),
        ]
        self.default_utility = GenericUtilitySymbol()

        self.parking_symbol = ParkingSymbol()
        self.road_symbol = RoadSymbol()
        self.gate_symbol = GateSymbol()

    def _usage(self, svg):
        usage = getattr(svg, self._USAGE_ATTR, None)
        if usage is None:
            usage = OrderedDict()
            setattr(svg, self._USAGE_ATTR, usage)
        return usage

    def register(self, svg, symbol):
        self._usage(svg)[symbol.symbol_key] = symbol
        return symbol

    def used_symbols(self, svg):
        return list(self._usage(svg).values())

    def _match(self, text: str, candidates):
        raw = str(text or "").lower()
        for keywords, symbol in candidates:
            if any(keyword in raw for keyword in keywords):
                return symbol
        return None

    def machine_for(self, machine):
        text = " ".join(
            str(value or "")
            for value in (
                getattr(machine, "machine_type", ""),
                getattr(machine, "name", ""),
                getattr(machine, "code", ""),
            )
        )
        return self._match(text, self.machine_symbols) or self.default_machine

    def utility_for(self, utility):
        text = " ".join(
            str(value or "")
            for value in (
                getattr(utility, "name", ""),
                getattr(utility, "category", ""),
                getattr(utility, "code", ""),
            )
        )
        return self._match(text, self.utility_symbols) or self.default_utility

    def parking_for(self, _parking=None):
        return self.parking_symbol

    def road_for(self, _road=None):
        return self.road_symbol

    def gate_for(self, _gate=None):
        return self.gate_symbol

    def legend_layout(self, svg, x, y, width, items):
        if not items:
            return []

        columns = 2 if len(items) > 8 else 1
        rows = ceil(len(items) / columns)
        column_width = width / columns
        row_height = 7.0
        preview_size = 5.0
        padding_x = 5.0
        padding_y = 4.0
        title_height = 9.0

        placements = []
        for index, symbol in enumerate(items):
            column = index // rows
            row = index % rows
            item_x = x + column * column_width + padding_x
            item_y = y + title_height + padding_y + row * row_height
            placements.append(
                (
                    symbol,
                    SymbolPlacement(
                        x=item_x,
                        y=item_y,
                        width=preview_size,
                        height=preview_size,
                    ),
                )
            )
        return placements


symbol_library = SymbolLibrary()
