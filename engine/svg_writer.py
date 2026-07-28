"""=========================================================
Module  : SVG Writer
File    : svg_writer.py
Version : 0.1.0
========================================================="""
from pathlib import Path
from types import SimpleNamespace

from engine.layout.sheet_layout_engine import SheetLayoutEngine
from engine.geometry import GeometryEngine
from engine.renderers.border_renderer import BorderRenderer
from engine.renderers.logistics_renderer import LogisticsRenderer
from engine.renderers.legend_renderer import LegendRenderer
from engine.renderers.north_arrow_renderer import NorthArrowRenderer
from engine.renderers.parking_renderer import ParkingRenderer
from engine.renderers.plot_renderer import PlotRenderer
from engine.renderers.road_renderer import RoadRenderer
from engine.renderers.scalebar_renderer import ScaleBarRenderer
from engine.renderers.titleblock_renderer import TitleBlockRenderer
from engine.renderers.utility_renderer import UtilityRenderer
from engine.renderers.building_renderer import BuildingRenderer
from engine.renderers.machine_renderer import MachineRenderer
from engine.renderers.flow_renderer import FlowRenderer


class SVGWriter:
    def __init__(self, project=None, plot=None, geometry=None):
        self.width = 420
        self.height = 297
        self.output_folder = Path("output")
        self.output_folder.mkdir(exist_ok=True)
        self.filename = self.output_folder / "ga001.svg"
        self.project = project
        self.plot = plot
        self.geometry = geometry or GeometryEngine()
        self.fragments = []

    def add(self, fragment):
        self.fragments.append(fragment)

    def render(self):
        self.fragments = []
        drawing = getattr(self.project, "drawing", {}) if self.project is not None else {}
        sheet_name = drawing.get("sheet", "A3") if isinstance(drawing, dict) else "A3"
        sheet = SheetLayoutEngine(sheet_name).create_sheet()
        self.add(BorderRenderer().render(sheet.border_area, sheet.frame_area))

        title_project = getattr(self.project, "project", self.project) if self.project is not None else None
        TitleBlockRenderer(self, self.geometry).draw(title_project, sheet.titleblock_area)
        NorthArrowRenderer(self, self.geometry).draw(sheet.north_area)

        if self.plot is not None:
            self.geometry.plot_origin_x = sheet.drawing_area.x
            self.geometry.plot_origin_y = sheet.drawing_area.y
            PlotRenderer(self, self.geometry).draw(self.plot)

        project = self.project or SimpleNamespace(
            buildings=[],
            roads=[],
            parkings=[],
            utilities=[],
            logistics=[],
            machines=[],
        )

        RoadRenderer(self, self.geometry).draw(project)
        BuildingRenderer(self, self.geometry).draw(project.buildings)
        MachineRenderer(self, self.geometry).draw(project)
        FlowRenderer(self, self.geometry).draw(project)
        ParkingRenderer(self, self.geometry).draw(project)
        UtilityRenderer(self, self.geometry).draw(project)
        LogisticsRenderer(self, self.geometry).draw(project)

        LegendRenderer(self, self.geometry).draw(sheet.legend_area)
        ScaleBarRenderer(self, self.geometry).draw(sheet.scalebar_area)

        return self.fragments

    def export(self):
        layout = "".join(self.fragments)
        svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{self.width}mm"
     height="{self.height}mm"
     viewBox="0 0 {self.width} {self.height}">
<rect
    x="0"
    y="0"
    width="{self.width}"
    height="{self.height}"
    fill="white"/>{layout}</svg>"""
        with open(self.filename, "w", encoding="utf-8") as fp:
            fp.write(svg)
        print("SVG File Created.")
        print(f"Output : {self.filename}")
        return self.filename

    def create(self):
        self.render()
        return self.export()

