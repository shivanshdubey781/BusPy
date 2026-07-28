"""
-------------------------------------------------------
Production Flow Renderer
-------------------------------------------------------
"""

from types import SimpleNamespace

from engine.renderers.base_renderer import BaseRenderer
from engine.routing.route_planner import RoutePlanner
from engine.routing.spatial_resolver import SpatialResolver
from engine.routing.orthogonal_router import OrthogonalRouter
from engine.routing.path_builder import PathBuilder


class FlowRenderer(BaseRenderer):

    def __init__(self, svg, geometry, project):
        super().__init__(svg, geometry)
        self.project = project
        self.planner = RoutePlanner()
        self.resolver = SpatialResolver(clearance=3.0)
        self.router = OrthogonalRouter()
        self.builder = PathBuilder()

    def render(self):
        if not hasattr(self.project, "flow_steps"):
            return

        print()
        print("Rendering Production Flow...")
        print()

        self.svg.add("\n<!-- Production Flow -->\n")

        self.planner.clear()

        for step in self.project.flow_steps:

            if not step.from_building:
                continue

            if not step.to_building:
                continue

            self.planner.add_segment(
                step.name,
                step.from_building,
                step.to_building,
            )

        self.planner.optimize()
        segments = self.planner.get_segments()

        self.planner.summary()

        for segment in segments:

            b1 = segment.source_building
            b2 = segment.destination_building

            source = SimpleNamespace(
                page_x=b1.page_x,
                page_y=b1.page_y,
                page_width=b1.length_m,
                page_height=b1.width_m,
            )
            destination = SimpleNamespace(
                page_x=b2.page_x,
                page_y=b2.page_y,
                page_width=b2.length_m,
                page_height=b2.width_m,
            )

            start_port, end_port = self.resolver.resolve(
                source,
                destination,
            )

            points = self.router.route(
                self.scale(start_port.x),
                self.scale(start_port.y),
                self.scale(end_port.x),
                self.scale(end_port.y),
            )

            svg = self.builder.build_svg(
                points,
                stroke="#0066CC",
                width=1.8,
            )

            self.svg.add(svg)

            print(
                f"{segment.step_name}"
                f" : "
                f"{b1.code}"
                f" -> "
                f"{b2.code}"
            )

        print()
        print("Production Flow Rendered.")
