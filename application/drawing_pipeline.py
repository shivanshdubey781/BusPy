"""
=========================================================
Crestview Engineering Platform (CEP)
Drawing Pipeline

Version : 0.7.0
Status  : CEP v0.7 Release
=========================================================
"""

from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

from engine.canvas import Canvas
from engine.config import Config
from engine.geometry import GeometryEngine
from engine.layer import LayerEngine
from engine.logger import CEPLogger
from layout.machine_layout_engine import MachineLayoutEngine
from repository.repository import Repository
from repository.process_repository import ProcessRepository
from exporters.svg_exporter import SVGExporter
from models.building import Building
from core.validation_engine import ValidationEngine
from core.process_engine import ProcessEngine
from repository.placement_repository import PlacementRepository
from core.placement_engine import PlacementEngine
from repository.flow_repository import FlowRepository
from core.flow_engine import FlowEngine
from core.analysis.distance_engine import DistanceEngine
from core.analysis.travel_engine import TravelEngine
from core.analysis.capacity_engine import CapacityEngine
from core.analysis.utilization_engine import UtilizationEngine
from core.analysis.cost_engine import CostEngine
from core.optimization_engine import OptimizationEngine
from core.executive_dashboard_engine import ExecutiveDashboardEngine
from core.report_engine import ReportEngine
from core.excel_export_engine import ExcelExportEngine
from core.pdf_report_engine import PdfReportEngine
from engine.factory_intelligence import FactoryIntelligenceEngine, FactoryIntelligenceInputPipeline

APP_NAME = "Crestview Engineering Platform"
VERSION = "0.7.0"


class DrawingPipeline:
    """
    Application conductor for the CEP drawing workflow.

    Pipeline (v0.2.0):
        Repository → Project → Geometry → Layout → Renderers → SVG

    Render order:
        border, title block, north arrow, plot, roads, buildings,
        machines, parking, utilities, logistics, dimensions, legends.
    """

    def __init__(self):
        self.config = None
        self.logger = None
        self.repository = None
        self.project = None
        self.geometry = None
        self.layout = None
        self.canvas = None
        self.layer_engine = None
        self.exporter = None
        self.output_file = None

    def run(self):
        self.banner()
        self.environment()
        self.load_configuration()
        self.load_repository()
        
        # Load process separately
        process_repo = ProcessRepository()
        self.process_engine = ProcessEngine(process_repo)
        self.process_steps = self.process_engine.initialize()
        self.project.process_steps = self.process_steps
        
        from core.engine_manager import EngineManager

        # Instantiate Engines
        validation_engine = ValidationEngine(self.project, self.process_steps)
        
        self.geometry = GeometryEngine()
        self.project.geometry_scale = self.geometry.scale
        self.project.drawing = {
            "name": "Factory GA",
            "drawing_no": "GA-001",
            "revision": "A",
            "file": "output/ga001.svg",
            "scale": self.geometry.scale,
            "sheet": "A3",
        }
        self.apply_transitional_layout()
        
        placement_repo = PlacementRepository()
        placement_rules = placement_repo.load()
        placement_engine = PlacementEngine(self.project, placement_rules)
        
        self.layout = MachineLayoutEngine(self.project, self.geometry)
        
        flow_repo = FlowRepository()
        flow_steps = flow_repo.load()
        flow_engine = FlowEngine(self.project, flow_steps)
        
        distance_engine = DistanceEngine(self.project)
        travel_engine = TravelEngine(self.project)
        capacity_engine = CapacityEngine(self.project, self.process_steps)
        utilization_engine = UtilizationEngine(self.project)
        cost_engine = CostEngine(self.project)
        optimization_engine = OptimizationEngine(self.project)
        executive_dashboard_engine = ExecutiveDashboardEngine(self.project)

        # Setup and Run Engine Manager
        manager = EngineManager()
        manager.add(validation_engine)
        manager.add(self.geometry)
        manager.add(placement_engine)
        manager.add(self.layout)
        manager.add(flow_engine)
        manager.add(distance_engine)
        manager.add(travel_engine)
        manager.add(capacity_engine)
        manager.add(utilization_engine)
        manager.add(cost_engine)
        manager.add(optimization_engine)
        manager.add(executive_dashboard_engine)
        
        manager.execute()

        # Factory Intelligence integration
        print("\n============================================================")
        print("FACTORY INTELLIGENCE")
        print("============================================================")
        fi_config = getattr(self.config, "factory_intelligence", None)
        fi_enabled = getattr(fi_config, "enabled", False) if fi_config is not None else False
        if fi_enabled:
            print("\nFactory Intelligence")
            print("Initializing...")
            package2_root = Path("PDP") / "Package-2" / "ICVMSP"
            master_layout = package2_root / "01_Master_Inputs" / "Drawings" / "Plant_layout.jpeg"
            master_annotations = package2_root / "01_Master_Inputs" / "Drawings" / "MSL-001.annotations.json"
            digital_factory_model = None
            if master_layout.exists():
                input_pipeline = FactoryIntelligenceInputPipeline()
                try:
                    input_result = input_pipeline.build(
                        master_layout,
                        annotations_path=master_annotations,
                        model_id="MSL-001",
                        title="Master Site Layout",
                        revision="Rev-00",
                        status="Engineering Baseline",
                    )
                    digital_factory_model = input_result.model
                    self.project.digital_factory_model = digital_factory_model
                except Exception as e:
                    print(f"Digital Factory Model build failed: {e}")
            fi_engine = FactoryIntelligenceEngine()
            try:
                result = fi_engine.analyze(
                    project=self.project,
                    capacities=getattr(self.project.analysis, "capacity", None),
                    utilizations=getattr(self.project.analysis, "utilization", None),
                    layouts=getattr(self.project.analysis, "layout", None),
                    scenarios=getattr(self.project.analysis, "scenario", None),
                    digital_factory_model=digital_factory_model,
                )
            except Exception as e:
                print(f"Factory Intelligence failed: {e}")
                result = None
            self.project.factory_intelligence_result = result
            if result:
                print("\nExecutive Summary")
                print("Factory Score")
                print(f"{result.factory_score}")
                print("Factory Readiness")
                print(f"{result.factory_readiness}")
                # Primary Bottleneck
                primary = getattr(result.bottleneck_analysis, "primary", None)
                if primary:
                    name = getattr(primary, "step_name", "N/A")
                    print("Primary Bottleneck")
                    print(name)
                # Best Layout
                layout_rankings = getattr(result.layout_comparison, "rankings", [])
                if layout_rankings:
                    best_layout = layout_rankings[0]
                    name = getattr(best_layout, "name", str(best_layout))
                    print("Best Layout")
                    print(name)
                # Best Scenario
                scenario_results = getattr(result.scenario_comparison, "results", [])
                if scenario_results:
                    best_scenario = scenario_results[0]
                    name = getattr(best_scenario, "name", str(best_scenario))
                    print("Best Scenario")
                    print(name)
                # Recommendations
                recs = getattr(result.recommendations, "reports", [])
                print("Recommendation Count")
                print(len(recs))
                print("Recommendation Preview")
                for rec in recs[:3]:
                    code = getattr(rec, "code", "N/A")
                    desc = getattr(rec, "description", "")
                    severity = getattr(rec, "severity", "")
                    print(f"{code}  {desc}  {severity}")
                print("\nFactory Intelligence")
                print("OK")
        else:
            print("\nFactory Intelligence")
            print("DISABLED")
        
        from core.rendering.rendering_engine import RenderingEngine
        from core.rendering.building_renderer import BuildingRenderer
        from engine.renderers.dimension_renderer import DimensionRenderer
        from engine.renderers.titleblock_renderer import TitleBlockRenderer
        from engine.renderers.north_arrow_renderer import NorthArrowRenderer
        from engine.renderers.legend_renderer import LegendRenderer
        from engine.renderers.scalebar_renderer import ScaleBarRenderer
        from core.rendering.machine_renderer import MachineRenderer
        from core.rendering.flow_renderer import FlowRenderer
        from core.rendering.canvas_engine import Canvas
        from core.rendering.layer_engine import LayerEngine
        
        self.canvas = Canvas()
        self.layer_engine = LayerEngine()
        
        self.exporter = SVGExporter(
            project=self.project,
            plot=self.project.plot,
            geometry=self.geometry,
        )
        
        building_renderer = BuildingRenderer(self.exporter, self.geometry, self.project.buildings)
        dimension_renderer = DimensionRenderer(self.exporter, self.geometry)
        titleblock_renderer = TitleBlockRenderer(self.exporter, self.geometry)
        north_arrow_renderer = NorthArrowRenderer(self.exporter, self.geometry)
        legend_renderer = LegendRenderer(self.exporter, self.geometry)
        scale_bar_renderer = ScaleBarRenderer(self.exporter, self.geometry)
        machine_renderer = MachineRenderer(self.exporter, self.geometry, self.project)
        flow_renderer = FlowRenderer(self.exporter, self.geometry, self.project)
        
        render_engine = RenderingEngine(
            canvas=self.canvas,
            layers=self.layer_engine,
            building_renderer=building_renderer,
            dimension_renderer=dimension_renderer,
            titleblock_renderer=titleblock_renderer,
            north_arrow_renderer=north_arrow_renderer,
            legend_renderer=legend_renderer,
            scale_bar_renderer=scale_bar_renderer,
            machine_renderer=machine_renderer,
            flow_renderer=flow_renderer,
            project=self.project,
        )
        render_engine.execute()
        
        self.export()
        self.project.drawing["file"] = str(self.output_file)
        report_engine = ReportEngine(self.project)
        report_engine.execute()
        excel_export_engine = ExcelExportEngine(self.project)
        excel_export_engine.execute()
        pdf_report_engine = PdfReportEngine(self.project)
        pdf_report_engine.execute()
        self.finish()
        return self.output_file

    def banner(self):
        print("============================================================")
        print("               Crestview Engineering Platform")
        print("                       Version 0.7.0")
        print("                    ARCHITECTURE FROZEN")
        print("============================================================")

    def environment(self):
        print("\nChecking Environment...\n")
        print(f"Project Folder : {Path.cwd()}")
        print(f"Current Time   : {datetime.now()}")
        print("\nEnvironment OK")

    def load_configuration(self):
        print("\nLoading Configuration...\n")
        self.config = Config()
        self.config.load()

        self.logger = CEPLogger()
        self.logger.info("CEP Started")
        self.logger.info("Configuration Loaded")

        print("Configuration Loaded Successfully.")

    def load_repository(self):
        print("\nLoading Repository...\n")

        self.repository = Repository()
        self.repository.load_project()
        self.repository.load_plot()
        self.repository.load_buildings()
        self.repository.load_departments()
        self.repository.load_machines()
        self.repository.load_utilities()
        self.repository.load_roads()
        self.repository.load_parking()
        self.repository.load_logistics()

        self.project = SimpleNamespace(
            project=self.repository.get_project(),
            analysis=self.repository.get_project().analysis,
            plot=self.repository.get_plot(),
            buildings=self.repository.get_buildings(),
            departments=self.repository.get_departments(),
            machines=self.repository.get_machines(),
            utilities=self.repository.get_utilities(),
            roads=self.repository.get_roads(),
            parkings=self.repository.get_parking(),
            logistics=self.repository.get_logistics(),
        )
        self.project.capacity = self.project.analysis.capacity
        self.project.production_target = 40
        self.project.plant_config = {
            "shift_hours": 8,
            "working_days": 25,
            "productive_minutes": 500,
            "forklift_speed": 120,
        }
        self.project.cost_config = {
            "labour_rate_per_hour": 450,
            "power_rate_per_kwh": 8.50,
            "forklift_cost_per_hour": 900,
            "machine_running_cost_per_hour": 250,
            "overhead_per_month": 1500000,
            "maintenance_percent": 5,
        }

        self.describe_repository()

        self.logger.info("Repository Loaded")
        self.logger.info("Project Loaded")
        self.logger.info("Plot Loaded")
        self.logger.info("Buildings Loaded")
        self.logger.info("Departments Loaded")
        self.logger.info("Machines Loaded")
        self.logger.info("Utilities Loaded")
        self.logger.info("Roads Loaded")
        self.logger.info("Parking Loaded")
        self.logger.info("Logistics Loaded")

    def describe_repository(self):
        print("Repository Loaded Successfully.\n")
        print("Project :", self.project.project.project_name)
        print("Client  :", self.project.project.client)
        print("Location:", self.project.project.location)
        print()
        print("Plot Number :", self.project.plot.plot_number)
        print("Length (m) :", self.project.plot.length_m)
        print("Width  (m) :", self.project.plot.width_m)
        print("Area   (sqm):", self.project.plot.area_sqm)
        self.print_collection(
            "Buildings",
            self.project.buildings,
            lambda item: (
                f"  {item.building_id}  {item.name}  "
                f"({item.length_m}m x {item.width_m}m)"
            ),
        )
        self.print_collection(
            "Departments",
            self.project.departments,
            lambda item: f"  {item.department_id}  {item.name}  ({item.code})",
        )
        self.print_collection(
            "Machines",
            self.project.machines,
            lambda item: f"  {item.code}  {item.name}",
        )
        self.print_collection(
            "Utilities",
            self.project.utilities,
            lambda item: f"  {item.utility_id}  {item.name}  ({item.capacity})",
        )
        self.print_collection(
            "Roads",
            self.project.roads,
            lambda item: (
                f"  {item.road_id}  {item.name}  "
                f"({item.width_m}m x {item.length_m}m)"
            ),
        )
        self.print_collection(
            "Parking",
            self.project.parkings,
            lambda item: f"  {item.parking_id}  {item.name}  ({item.capacity})",
        )
        self.print_collection(
            "Logistics",
            self.project.logistics,
            lambda item: f"  {item.logistics_id}  {item.flow}",
        )

    def print_collection(self, title, items, formatter):
        print(f"\n{title}")
        for item in items:
            print(formatter(item))

    def initialize_geometry(self):
        print()
        self.geometry = GeometryEngine()
        self.geometry.initialize()
        self.apply_transitional_layout()
        self.logger.info("Geometry Engine Initialized")

    def apply_transitional_layout(self):
        """
        Transitional v0.2.0 layout bridge.

        Assigns page_x / page_y directly onto each Building instance so that
        MachineLayoutEngine.calculate() and Building.local_to_page() work
        without needing a full layout engine for buildings yet.

        The offset_x / offset_y properties remain for BuildingRenderer
        backward compatibility until the building layout engine is introduced.
        """
        Building.code = property(lambda self: self.building_id)
        Building.length = property(lambda self: self.length_m)
        Building.width = property(lambda self: self.width_m)

        # Temporary page coordinates (SVG mm) — will move to BuildingLayoutEngine
        temp_coords = {
            "B001": (40, 42),
            "B005": (35, 95),
            "B002": (95, 42),
            "B003": (95, 110),
            "B004": (132.5, 178),
            "B006": (245, 42),
        }
        Building.temp_x = property(
            lambda self: temp_coords.get(self.building_id, (0, 0))[0]
        )
        Building.temp_y = property(
            lambda self: temp_coords.get(self.building_id, (0, 0))[1]
        )
        Building.offset_x = property(lambda self: self.temp_x - 35)
        Building.offset_y = property(lambda self: self.temp_y - 35)

        # Write page_x / page_y in effective metres onto each building
        # so that Building.local_to_page() + renderer self.scale() → SVG mm.
        #   effective_metres = SVG_mm × geometry.scale
        for building in self.project.buildings:
            building.page_x = building.temp_x * self.geometry.scale
            building.page_y = building.temp_y * self.geometry.scale

    def export(self):
        self.output_file = self.exporter.export()
        self.logger.info("SVG File Created")

    def finish(self):
        print("\nLogger Initialized.")
        print("\nCEP Bootstrap Successful.\n")
        print("=" * 56)
        print("CEP Version : 0.7.0")
        print("Repository Layer         OK")
        print("Validation Engine        OK")
        print("Process Engine           OK")
        print("Placement Engine         OK")
        print("Flow Engine              OK")
        print("Distance Engine          OK")
        print("Travel Engine            OK")
        print("Utilization Engine       OK")
        print("Cost Engine              OK")
        print("Optimization Engine      OK")
        print("Executive Dashboard      OK")
        print("Report Engine            OK")
        print("Excel Export Engine      OK")
        print("PDF Report Engine        OK")
        print("Geometry Layer           OK")
        print("Layout Engine            OK")
        print("Rendering Layer          OK")
        print("Application Layer        OK")
        print("\nARCHITECTURE FROZEN")
        print("=" * 56)
