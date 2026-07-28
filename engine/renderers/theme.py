"""=========================================================
Module  : Renderer Theme
File    : theme.py
Version : 0.1.0
========================================================="""

from core.style_manager import style_manager

from .line_style import (
    LineStyle,
    BUILDING,
    CENTER,
    DIMENSION,
    GRID,
    HIDDEN,
    MACHINE,
    PARKING,
    PLOT,
    ROAD,
    UTILITY,
)
from .text_style import (
    BUILDING_ID,
    BUILDING_NAME,
    BUILDING_SIZE,
    DIMENSION as DIMENSION_TEXT,
    DRAWING_TITLE,
    LEGEND_ITEM,
    LEGEND_TITLE,
    MACHINE as MACHINE_TEXT,
    NORTH,
    TITLE_LABEL,
    TITLE_VALUE,
)


class Theme:
    """Central access point for renderer line and text styles."""

    _TEXT_STYLES = {
        "building_id": BUILDING_ID,
        "building_name": BUILDING_NAME,
        "building_size": BUILDING_SIZE,
        "dimension": DIMENSION_TEXT,
        "drawing_title": DRAWING_TITLE,
        "legend_title": LEGEND_TITLE,
        "legend_item": LEGEND_ITEM,
        "machine": MACHINE_TEXT,
        "north": NORTH,
        "title_label": TITLE_LABEL,
        "title_value": TITLE_VALUE,
        "utility": MACHINE_TEXT,
        "symbol": MACHINE_TEXT,
    }

    _LINE_STYLES = {
        "plot": PLOT,
        "building": BUILDING,
        "machine": MACHINE,
        "road": ROAD,
        "parking": PARKING,
        "utility": UTILITY,
        "dimension": DIMENSION,
        "center": CENTER,
        "hidden": HIDDEN,
        "grid": GRID,
    }

    def fill(self, name: str) -> str:
        return style_manager.get(name)["fill"]

    def stroke(self, name: str) -> str:
        return style_manager.get(name)["stroke"]

    def stroke_width(self, name: str) -> float:
        return float(style_manager.get(name)["stroke_width"])

    def line(self, name: str) -> LineStyle:
        if name in self._LINE_STYLES:
            return self._LINE_STYLES[name]

        return LineStyle(
            color=self.stroke(name),
            width=self.stroke_width(name),
        )

    def text(self, name: str):
        return self._TEXT_STYLES.get(name, LEGEND_ITEM)


theme = Theme()
