"""=========================================================
Module  : Utility Renderer
File    : utility_renderer.py
Version : 0.0.24
========================================================="""

from .base_renderer import BaseRenderer
from engine.renderers.symbol_library import symbol_library


class UtilityRenderer(BaseRenderer):
    def draw(self, project):
        for utility in project.utilities:
            self.draw_utility(utility)

    def draw_utility(self, utility):
        x = self.page_x(utility.offset_x)
        y = self.page_y(utility.offset_y)

        w = self.scale(utility.length)
        h = self.scale(utility.width)

        symbol = symbol_library.utility_for(utility)
        symbol_library.register(self.svg, symbol)
        symbol.draw(self.svg, x, y, w, h, utility.code)
