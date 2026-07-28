"""=========================================================
Module  : Parking Renderer
File    : parking_renderer.py
Version : 0.0.25
========================================================="""

from .base_renderer import BaseRenderer
from engine.renderers.symbol_library import symbol_library


class ParkingRenderer(BaseRenderer):
    def draw(self, project):
        for parking in project.parkings:
            self.draw_parking(parking)

    def draw_parking(self, parking):
        x = self.page_x(parking.offset_x)
        y = self.page_y(parking.offset_y)

        w = self.scale(parking.length)
        h = self.scale(parking.width)

        symbol = symbol_library.parking_for(parking)
        symbol_library.register(self.svg, symbol)
        symbol.draw(
            self.svg,
            x,
            y,
            w,
            h,
            parking.code,
        )
