"""
=========================================================
Module  : Building Renderer
Version : 0.0.25
Professional Building Renderer
=========================================================
"""

from engine.renderers.base_renderer import BaseRenderer
from core.style_manager import style_manager
from engine.renderers.line_style import BUILDING as BUILDING_LINE
from engine.renderers.text_style import BUILDING_ID, BUILDING_NAME, BUILDING_SIZE


class BuildingRenderer(BaseRenderer):
    def __init__(self, svg, geometry, buildings):
        super().__init__(svg, geometry)
        self.buildings = buildings

    def render(self):
        self.svg.add("\n<!-- Buildings -->\n")
        print("\nRendering Buildings...\n")

        for building in self.buildings:
            self.draw_building(building)
        print("\nBuilding Rendering Completed.")

    def draw_building(self, building):
        x = self.page_x(building.offset_x)
        y = self.page_y(building.offset_y)

        width = self.scale(building.length)
        height = self.scale(building.width)

        style = style_manager.get("building")

        code = getattr(building, "code", "")
        name = getattr(building, "name", "")
        length = getattr(building, "length", 0)
        bwidth = getattr(building, "width", 0)

        cx = x + width / 2
        top_padding = max(2.0, min(height * 0.14, 4.0))
        bottom_padding = top_padding
        content_top = y + top_padding
        content_bottom = y + height - bottom_padding
        content_height = max(1.0, content_bottom - content_top)
        row_height = content_height / 3

        code_y = content_top + row_height * 0.5
        name_y = content_top + row_height * 1.5
        dims_y = content_top + row_height * 2.5
        code_size = self._fit_text_size(code, BUILDING_ID.font_size, width - 4, 10, 4, row_height)
        name_size = self._fit_text_size(name, BUILDING_NAME.font_size, width - 4, 10, 4, row_height)
        dims_text = f"{length:.0f} x {bwidth:.0f} m"
        dims_size = self._fit_text_size(dims_text, BUILDING_SIZE.font_size, width - 4, 9, 4, row_height)

        self.svg.add(f"""
<!-- {code} -->

<rect
    x="{x:.2f}"
    y="{y:.2f}"
    width="{width:.2f}"
    height="{height:.2f}"
    fill="{style['fill']}"
    stroke="{BUILDING_LINE.color}"
    stroke-width="{BUILDING_LINE.width}"/>

""")

        self.text(
            cx,
            code_y,
            code,
            size=code_size,
            anchor=BUILDING_ID.anchor,
            weight=BUILDING_ID.font_weight,
            family=BUILDING_ID.font_family,
            fill=BUILDING_ID.fill,
        )

        self.text(
            cx,
            name_y,
            name,
            size=name_size,
            anchor=BUILDING_NAME.anchor,
            weight=BUILDING_NAME.font_weight,
            family=BUILDING_NAME.font_family,
            fill=BUILDING_NAME.fill,
        )

        self.text(
            cx,
            dims_y,
            dims_text,
            size=dims_size,
            anchor=BUILDING_SIZE.anchor,
            weight=BUILDING_SIZE.font_weight,
            family=BUILDING_SIZE.font_family,
            fill=BUILDING_SIZE.fill,
        )

    def _fit_text_size(self, text, base_size, available_width, max_size, min_size, available_height=None):
        if not text:
            return min_size

        avg_char_width = 0.56
        estimated = available_width / max(1, len(text) * avg_char_width)
        fitted = min(base_size, max_size, estimated)
        if available_height is not None:
            fitted = min(fitted, available_height * 0.82)
        return max(min_size, round(fitted, 1))
