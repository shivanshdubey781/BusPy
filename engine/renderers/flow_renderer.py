"""
-------------------------------------------------------
Production Flow Renderer
-------------------------------------------------------
"""

from .base_renderer import BaseRenderer
from engine.renderers.arrow_renderer import ArrowRenderer
from engine.renderers.flow_style import MATERIAL
from engine.routing.collision_engine import CollisionEngine, Obstacle
from engine.routing.orthogonal_router import OrthogonalRouter
from engine.routing.path_builder import PathBuilder


class FlowRenderer(BaseRenderer):

    def __init__(self, svg):
        super().__init__(svg)
        self.arrow = ArrowRenderer(self.svg)
        self.router = OrthogonalRouter()
        self.collision = CollisionEngine(clearance=4.0)
        self.builder = PathBuilder()

    def draw(self, project):

        if not hasattr(project, "flow_steps"):
            return

        print()
        print("Rendering Production Flow...")
        print()

        self.svg.add("\n<!-- Production Flow -->\n")

        for step in project.flow_steps:

            if not step.from_building:
                continue

            if not step.to_building:
                continue

            b1 = step.from_building
            b2 = step.to_building

            x1 = self.scale(b1.page_x) + self.scale(b1.length_m) / 2
            y1 = self.scale(b1.page_y) + self.scale(b1.width_m) / 2

            x2 = self.scale(b2.page_x) + self.scale(b2.length_m) / 2
            y2 = self.scale(b2.page_y) + self.scale(b2.width_m) / 2

            obstacles = []

            obstacles.append(
                Obstacle(
                    x=300,
                    y=245,
                    width=110,
                    height=45
                )
            )

            points = self.router.route(
                x1,
                y1,
                x2,
                y2
            )

            points = self.collision.adjust(
                points,
                obstacles
            )

            self.arrow.draw_polyline_arrow(
                points,
                style=MATERIAL
            )

            print(
                f"{step.name}"
                f" : "
                f"{b1.code}"
                f" -> "
                f"{b2.code}"
            )

        print()
        print("Production Flow Rendered.")
