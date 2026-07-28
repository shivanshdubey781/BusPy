"""=========================================================
Module  : Base Renderer
File    : base_renderer.py
Version : 0.0.25
========================================================="""

from html import escape


class BaseRenderer:
    """
    Base class for all CEP renderers.
    """

    def __init__(self, svg, geometry):
        self.svg = svg
        self.geometry = geometry

    def page_x(self, offset_x):
        return self.geometry.plot_origin_x + offset_x

    def page_y(self, offset_y):
        return self.geometry.plot_origin_y + offset_y

    def scale(self, value):
        return value / self.geometry.scale

    def text(self, x, y, value, size=3, anchor="start", weight=None,
             family="Arial", line_height=1.15, fill=None,
             text_length=None, length_adjust=None):
        lines = str(value).splitlines() or [""]
        size = float(size)

        attrs = [
            f'x="{x}"',
            f'y="{y}"',
            f'font-size="{size}"',
            f'font-family="{family}"',
            f'text-anchor="{anchor}"',
        ]

        if weight:
            attrs.append(f'font-weight="{weight}"')

        if fill:
            attrs.append(f'fill="{fill}"')

        if text_length is not None:
            attrs.append(f'textLength="{text_length}"')

        if length_adjust is not None:
            attrs.append(f'lengthAdjust="{length_adjust}"')

        if len(lines) == 1:
            attrs.append('dominant-baseline="middle"')
            self.svg.add(
                f'<text {" ".join(attrs)}>{escape(lines[0])}</text>'
            )
            return

        line_gap = size * line_height

        parts = [f'<text {" ".join(attrs)}>']
        for index, line in enumerate(lines):
            dy = 0 if index == 0 else line_gap
            parts.append(
                f'<tspan x="{x}" dy="{dy}">{escape(line)}</tspan>'
            )
        parts.append("</text>")
        self.svg.add("".join(parts))
