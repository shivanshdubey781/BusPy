"""=========================================================
Module  : Logistics Renderer
File    : logistics_renderer.py
Version : 0.0.24
========================================================="""

from .base_renderer import BaseRenderer
from engine.renderers.line_style import ROAD


class LogisticsRenderer(BaseRenderer):
    def draw(self, project):
        # Temporary hardcoded flow until repository-driven logistics nodes exist.
        self.draw_arrow(68, 112, 118, 112)
        self.draw_arrow(170, 76, 170, 138)
        self.draw_arrow(170, 148, 170, 194)

    def draw_arrow(self, x1, y1, x2, y2):
        self.svg.add(f'''
        <line
            x1="{x1}"
            y1="{y1}"
            x2="{x2}"
            y2="{y2}"
            stroke="{ROAD.color}"
            stroke-width="{ROAD.width}"/>
        ''')

        if abs(x2 - x1) >= abs(y2 - y1):
            if x2 >= x1:
                points = f"{x2},{y2} {x2 - 4},{y2 - 2.5} {x2 - 4},{y2 + 2.5}"
            else:
                points = f"{x2},{y2} {x2 + 4},{y2 - 2.5} {x2 + 4},{y2 + 2.5}"
        elif y2 >= y1:
            points = f"{x2},{y2} {x2 - 2.5},{y2 - 4} {x2 + 2.5},{y2 - 4}"
        else:
            points = f"{x2},{y2} {x2 - 2.5},{y2 + 4} {x2 + 2.5},{y2 + 4}"

        self.svg.add(f'''
        <polygon
            points="{points}"
            fill="{ROAD.color}"/>
        ''')
