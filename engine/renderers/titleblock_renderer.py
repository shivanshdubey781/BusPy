"""
=========================================================
CEP Title Block Renderer
Version : 0.4.0
=========================================================
"""

from .base_renderer import BaseRenderer
from datetime import datetime
from html import escape
from engine.renderers.line_style import PLOT, MACHINE as MACHINE_LINE
from engine.renderers.theme import theme
from engine.layout.page_region import PageRegion


class TitleBlockRenderer(BaseRenderer):

    def draw(self, project, region=None):

        self.project = project
        self.region = region or PageRegion("titleblock", 0, 0, 0, 0)

        self.draw_box()

        self.draw_header()

        self.draw_information()

    # ---------------------------------------------------------

    def value(self, *names, default=""):

        for name in names:

            if hasattr(self.project, name):
                value = getattr(self.project, name)

                if value not in (None, ""):
                    return value

            if isinstance(self.project, dict):

                if name in self.project:
                    value = self.project[name]

                    if value not in (None, ""):
                        return value

        return default

    # ---------------------------------------------------------

    def draw_box(self):

        x = self.region.x
        y = self.region.y
        w = self.region.width
        h = self.region.height

        self._add_rect(
            x,
            y,
            w,
            h,
            fill="white",
            stroke=PLOT.color,
            stroke_width=PLOT.width,
        )

        header_h = 11
        row_count = 6
        row_h = (h - header_h) / row_count
        label_w = min(40, w * 0.28)

        self._add_line(
            x,
            y + header_h,
            x + w,
            y + header_h,
            stroke=PLOT.color,
            stroke_width=MACHINE_LINE.width,
        )

        self._add_line(
            x + label_w,
            y + header_h,
            x + label_w,
            y + h,
            stroke=PLOT.color,
            stroke_width=MACHINE_LINE.width,
        )

        for index in range(1, row_count):
            yy = y + header_h + row_h * index
            self._add_line(
                x,
                yy,
                x + w,
                yy,
                stroke=PLOT.color,
                stroke_width=MACHINE_LINE.width,
            )

        self.x = x
        self.y = y
        self.w = w
        self.h = h

    # ---------------------------------------------------------

    def draw_header(self):
        title = "GENERAL ARRANGEMENT DRAWING"
        title_width = self.w - 8
        title_style = theme.text("drawing_title")
        title_font = self._fit_text_size(
            title,
            title_style.font_size,
            title_width,
            max_size=title_style.font_size,
            min_size=8.5,
        )
        self._add_text(
            self.x + self.w / 2,
            self.y + 5.0,
            title,
            font_size=title_font,
            font_family=title_style.font_family,
            font_weight=title_style.font_weight,
            text_anchor=title_style.anchor,
            fill=title_style.fill,
        )

    # ---------------------------------------------------------

    def draw_information(self):
        label_style = theme.text("title_label")
        value_style = theme.text("title_value")

        rows = [
            ("Project", self.value("name", "project_name")),
            ("Client", self.value("client")),
            ("Location", self.value("location")),
            ("Drawing", "GA001"),
            ("Revision", self.value("revision", default="0")),
            ("Date", datetime.now().strftime("%d-%m-%Y")),
        ]

        header_h = 11
        row_h = (self.h - header_h) / len(rows)
        label_w = min(40, self.w * 0.28)
        value_w = self.w - label_w - 6
        row_y = self.y + header_h + row_h / 2

        for key, value in rows:
            value_text = str(value)
            value_font = self._fit_text_size(
                value_text,
                value_style.font_size,
                value_w,
                max_size=value_style.font_size,
                min_size=4.5,
            )
            value_text = self._fit_to_width(value_text, value_font, value_w)
            self._add_text(
                self.x + 3,
                row_y,
                key,
                font_size=7,
                font_family=label_style.font_family,
                font_weight=label_style.font_weight,
                text_anchor=label_style.anchor,
                fill=label_style.fill,
            )

            self._add_text(
                self.x + label_w + 4,
                row_y,
                value_text,
                font_size=value_font,
                font_family=value_style.font_family,
                font_weight=value_style.font_weight,
                text_anchor=value_style.anchor,
                fill=value_style.fill,
            )

            row_y += row_h

    # ---------------------------------------------------------

    def _add_rect(self, x, y, w, h, **attrs):
        if hasattr(self.svg, "rect"):
            self.svg.add(
                self.svg.rect(
                    insert=(x, y),
                    size=(w, h),
                    **attrs,
                )
            )
        else:
            self.svg.add(f"""
<rect
x="{x}"
y="{y}"
width="{w}"
height="{h}"
{self._format_attrs(attrs)}/>
""")

    def _add_line(self, x1, y1, x2, y2, **attrs):
        if hasattr(self.svg, "line"):
            self.svg.add(
                self.svg.line(
                    start=(x1, y1),
                    end=(x2, y2),
                    **attrs,
                )
            )
        else:
            self.svg.add(f"""
<line
x1="{x1}"
y1="{y1}"
x2="{x2}"
y2="{y2}"
{self._format_attrs(attrs)}/>
""")

    def _add_text(self, x, y, value, **attrs):
        if hasattr(self.svg, "text"):
            self.svg.add(
                self.svg.text(
                    value,
                    insert=(x, y),
                    **attrs,
                )
            )
        else:
            self.svg.add(f"""
<text
x="{x}"
y="{y}"
{self._format_attrs(attrs)}>

{escape(str(value))}

</text>
""")

    def _format_attrs(self, attrs):
        parts = []
        for key, value in attrs.items():
            attr_name = key.replace("_", "-")
            parts.append(f'{attr_name}="{value}"')
        return "\n".join(parts)

    def _fit_text_size(self, text, base_size, max_width, max_size=None, min_size=6):
        max_size = max_size or base_size
        if not text:
            return min_size

        avg_char_width = 0.56
        estimated = max_width / max(1, len(text) * avg_char_width)
        fitted = min(base_size, max_size, estimated)
        return max(min_size, round(fitted, 1))

    def _fit_to_width(self, text, font_size, max_width):
        if not text:
            return ""

        avg_char_width = 0.56
        max_chars = max(1, int(max_width / max(1.0, font_size * avg_char_width)))
        if len(text) <= max_chars:
            return text
        if max_chars <= 1:
            return text[:1]
        return text[: max_chars - 1].rstrip() + "..."
