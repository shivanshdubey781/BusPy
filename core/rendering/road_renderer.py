"""
=========================================================
Module  : Road Renderer
Version : 0.0.25
=========================================================
"""

from engine.renderers.base_renderer import BaseRenderer
from engine.renderers.symbol_library import symbol_library


class RoadRenderer(BaseRenderer):
    def __init__(self, svg, geometry, roads):
        super().__init__(svg, geometry)
        self.roads = roads

    def render(self):
        for road in self.roads:
            self.draw_road(road)

    def draw_road(self, road):
        x = self.page_x(road.offset_x)
        y = self.page_y(road.offset_y)
        w = self.scale(road.length)
        h = self.scale(road.width)

        symbol = symbol_library.road_for(road)
        symbol_library.register(self.svg, symbol)
        symbol.draw(self.svg, x, y, w, h, road.code)
