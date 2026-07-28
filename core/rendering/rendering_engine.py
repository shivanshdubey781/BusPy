"""
-------------------------------------------------------
Crestview Engineering Platform

Rendering Engine
-------------------------------------------------------
"""

from core.config import Config
from drawing.drawing_manager import DrawingManager
from drawing.flow_drawing import FlowDrawing
from drawing.ga_drawing import GADrawing
from drawing.machine_drawing import MachineDrawing
from engine.layout.sheet_layout_engine import SheetLayoutEngine
from engine.renderers.north_arrow_renderer import NorthArrowRenderer
from engine.renderers.legend_renderer import LegendRenderer
from engine.renderers.scalebar_renderer import ScaleBarRenderer
from core.rendering.parking_renderer import ParkingRenderer
from core.rendering.road_renderer import RoadRenderer

class RenderingEngine:

    def __init__(
            self,
            canvas,
            layers,
            building_renderer,
            machine_renderer,
            flow_renderer,
            project=None,
            dimension_renderer=None,
            north_arrow_renderer=None,
            legend_renderer=None,
            scale_bar_renderer=None,
            titleblock_renderer=None):

        self.canvas = canvas
        self.layers = layers
        self.project = project

        self.building_renderer = building_renderer
        self.machine_renderer = machine_renderer
        self.flow_renderer = flow_renderer
        self.dimension_renderer = dimension_renderer
        self.north_arrow_renderer = north_arrow_renderer
        self.road_renderer = None
        self.parking_renderer = None

        self.legend_renderer = legend_renderer or LegendRenderer(self._dummy_svg(), None)
        self.scale_bar_renderer = scale_bar_renderer or ScaleBarRenderer(self._dummy_svg(), None)
        self.titleblock_renderer = titleblock_renderer

    def _dummy_svg(self):
        class _DummySvg:
            def add(self, fragment):
                return fragment

        return _DummySvg()

    def execute(self):

        print()
        print("Rendering Engine")
        print("-------------------------------")

        config = Config().load()
        smart_config = getattr(config, "smart_drawing", None)
        render_dimensions = (
            bool(getattr(smart_config, "render_dimensions", True))
            if smart_config is not None
            else True
        )

        self.canvas.initialize()

        self.layers.initialize()

        drawing = getattr(self.project, "drawing", {}) if self.project is not None else {}
        sheet_name = drawing.get("sheet", "A3") if isinstance(drawing, dict) else "A3"
        self.sheet = SheetLayoutEngine(sheet_name).create_sheet()

        manager = DrawingManager(self.project, self.sheet)
        manager.add(
            GADrawing(
                self.project,
                self.building_renderer,
                self.dimension_renderer if render_dimensions else None,
                self.road_renderer,
                None,
                self.parking_renderer,
            )
        )
        manager.add(MachineDrawing(self.project, self.machine_renderer))
        manager.add(FlowDrawing(self.project, self.flow_renderer))
        manager.render()

        if self.titleblock_renderer:
            print("Rendering Title Block...")
            title_project = getattr(self.project, "project", self.project)
            self.titleblock_renderer.draw(title_project, self.sheet.titleblock_area)

        if self.north_arrow_renderer:
            print("Rendering North Arrow...")
            self.north_arrow_renderer.draw(self.sheet.north_area)

        if self.legend_renderer:
            print("Rendering Legend...")
            self.legend_renderer.draw(self.sheet.legend_area)

        if self.scale_bar_renderer:
            print("Rendering Scale Bar...")
            self.scale_bar_renderer.draw(self.sheet.scalebar_area)

        print("-------------------------------")
        print("Rendering Complete.")
        print()
