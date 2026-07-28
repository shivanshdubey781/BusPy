"""
-------------------------------------------------------
Excel Export Engine
-------------------------------------------------------
"""

from datetime import datetime
from copy import copy
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from core.base_engine import BaseEngine
from core.config import Config
from engine.reporting.report_engine import ReportEngine


class ExcelExportEngine(BaseEngine):
    name = "Excel Export Engine"

    def __init__(self, project, factory_intelligence_result=None):
        self.project = project
        self.factory_intelligence_result = factory_intelligence_result
        if self.factory_intelligence_result is None:
            self.factory_intelligence_result = getattr(self.project, "factory_intelligence_result", None)
        self.output_file = Path("output") / "Engineering_Report.xlsx"
        self.config = Config().load()

    def execute(self, factory_intelligence_result=None):
        if factory_intelligence_result is not None:
            self.factory_intelligence_result = factory_intelligence_result
        elif self.factory_intelligence_result is None:
            self.factory_intelligence_result = getattr(self.project, "factory_intelligence_result", None)

        print()
        print("Excel Export Engine")
        print("-------------------------------")

        self.export()

        print("Excel Report Created.")
        return self.output_file

    def export(self):
        self.output_file.parent.mkdir(exist_ok=True)

        workbook = Workbook()
        workbook.remove(workbook.active)

        self.add_dashboard_sheet(workbook)
        self.add_smart_drawing_sheet(workbook)
        self.add_project_summary_sheet(workbook)
        self.add_buildings_sheet(workbook)
        self.add_departments_sheet(workbook)
        self.add_machines_sheet(workbook)
        self.add_utilities_sheet(workbook)
        self.add_roads_sheet(workbook)
        self.add_parking_sheet(workbook)
        self.add_production_flow_sheet(workbook)
        self.add_distance_sheet(workbook)
        self.add_travel_sheet(workbook)
        self.add_capacity_sheet(workbook)
        self.add_utilization_sheet(workbook)
        self.add_cost_sheet(workbook)
        self.add_revision_history_sheet(workbook)
        if self.has_factory_intelligence():
            self.add_factory_intelligence_sheets(workbook)

        workbook.save(self.output_file)

    def add_dashboard_sheet(self, workbook):
        dashboard = self.report().get("dashboard", {})
        analysis = self.report().get("analysis", {})
        capacity = analysis.get("capacity")
        cost = analysis.get("cost")

        rows = [
            ("KPI", "Value"),
            ("Factory Capacity", f"{dashboard.get('factory_capacity', 0):.0f} buses/month"),
            ("Target Production", dashboard.get("target", 0)),
            (
                "Capacity Reserve",
                f"{dashboard.get('factory_capacity', 0) - dashboard.get('target', 0):.0f}",
            ),
            ("Material Travel", f"{dashboard.get('travel', 0):.2f} m"),
            ("Travel Time", f"{dashboard.get('travel_time', 0):.2f} min"),
            ("Monthly Cost", self.format_money(getattr(cost, "monthly_operating_cost", 0))),
            ("Annual Cost", self.format_money(dashboard.get("annual_cost", 0))),
            ("Cost per Bus", self.format_money(dashboard.get("cost_per_bus", 0), compact=False)),
            ("Bottleneck", dashboard.get("bottleneck", getattr(capacity, "bottleneck_step", ""))),
            ("Factory Health", dashboard.get("health_score", 0)),
        ]

        sheet = workbook.create_sheet("Executive Dashboard")
        self.write_rows(sheet, rows, header=True)

    def add_smart_drawing_sheet(self, workbook):
        if not self._report_metrics_enabled():
            return

        smart = self.report().get("smart_drawing")
        if not smart:
            return

        rows = [
            ("Metric", "Value"),
            ("Overall Quality", f"{self.number(smart.get('overall_quality')):.0f} / 100"),
            ("Readability", f"{self.number(smart.get('readability')):.0f}"),
            ("Spacing", f"{self.number(smart.get('spacing')):.0f}"),
            ("Dimension Quality", f"{self.number(smart.get('dimension_quality')):.0f}"),
            ("Annotation Quality", f"{self.number(smart.get('annotation_quality')):.0f}"),
            ("Status", smart.get("status", ReportEngine.get_quality_status(smart.get("overall_quality", 0)))),
        ]

        recommendations = smart.get("recommendations", []) or ["Drawing already optimized"]
        for recommendation in recommendations:
            rows.append(("Recommendation", recommendation))

        sheet = workbook.create_sheet("Smart Drawing")
        self.write_rows(sheet, rows, header=True)

    def add_project_summary_sheet(self, workbook):
        project = self.report().get("project", {})
        drawing = self.report().get("drawing", {})
        plot = getattr(self.project, "plot", None)

        rows = [
            ("Field", "Value"),
            ("Project Name", project.get("name", "")),
            ("Client", project.get("client", "")),
            ("Location", project.get("location", "")),
            ("Plot Size", self.plot_size(plot)),
            ("Drawing Revision", drawing.get("revision", "")),
            ("Created Date", datetime.now().strftime("%Y-%m-%d")),
            ("CEP Version", "0.5"),
        ]

        sheet = workbook.create_sheet("Project Summary")
        self.write_rows(sheet, rows, header=True)

    def add_buildings_sheet(self, workbook):
        rows = [("ID", "Name", "Length", "Width", "Area")]
        for item in self.repository().get("buildings", []):
            rows.append((
                self.value(item, "building_id"),
                self.value(item, "name"),
                self.value(item, "length_m"),
                self.value(item, "width_m"),
                self.value(item, "length_m") * self.value(item, "width_m"),
            ))
        self.write_table(workbook, "Buildings", rows)

    def add_departments_sheet(self, workbook):
        rows = [("ID", "Name", "Code", "Head")]
        for item in self.repository().get("departments", []):
            rows.append((
                self.value(item, "department_id"),
                self.value(item, "name"),
                self.value(item, "code"),
                self.value(item, "head"),
            ))
        self.write_table(workbook, "Departments", rows)

    def add_machines_sheet(self, workbook):
        rows = [("Code", "Name", "Type", "Building", "Qty", "Power kW")]
        for item in self.repository().get("machines", []):
            rows.append((
                self.value(item, "code"),
                self.value(item, "name"),
                self.value(item, "machine_type"),
                self.value(item, "building_code"),
                self.value(item, "qty"),
                self.value(item, "power_kw"),
            ))
        self.write_table(workbook, "Machines", rows)

    def add_utilities_sheet(self, workbook):
        rows = [("ID", "Code", "Name", "Category", "Capacity")]
        for item in self.repository().get("utilities", []):
            rows.append((
                self.value(item, "utility_id"),
                self.value(item, "code"),
                self.value(item, "name"),
                self.value(item, "category"),
                self.value(item, "capacity"),
            ))
        self.write_table(workbook, "Utilities", rows)

    def add_roads_sheet(self, workbook):
        rows = [("ID", "Code", "Name", "Width", "Length", "Surface")]
        for item in self.repository().get("roads", []):
            rows.append((
                self.value(item, "road_id"),
                self.value(item, "code"),
                self.value(item, "name"),
                self.value(item, "width_m"),
                self.value(item, "length_m"),
                self.value(item, "surface"),
            ))
        self.write_table(workbook, "Roads", rows)

    def add_parking_sheet(self, workbook):
        rows = [("ID", "Code", "Name", "Vehicle Type", "Capacity")]
        for item in self.repository().get("parking", []):
            rows.append((
                self.value(item, "parking_id"),
                self.value(item, "code"),
                self.value(item, "name"),
                self.value(item, "vehicle_type"),
                self.value(item, "capacity"),
            ))
        self.write_table(workbook, "Parking", rows)

    def add_production_flow_sheet(self, workbook):
        rows = [("Step", "Process", "From", "To")]
        flow_steps = getattr(self.project, "flow_steps", None)
        if flow_steps is None:
            flow_steps = self.repository().get("production_process", [])

        for item in flow_steps:
            rows.append((
                self.value(item, "sequence"),
                self.value(item, "name"),
                self.value(item, "from_department", "source_department"),
                self.value(item, "to_department", "destination_department"),
            ))
        self.write_table(workbook, "Production Flow", rows)

    def add_distance_sheet(self, workbook):
        rows = [("Process", "Distance")]
        distance = self.report().get("analysis", {}).get("distance")
        for item in getattr(distance, "step_distances", []):
            rows.append((self.value(item, "step_name"), self.value(item, "distance")))
        self.write_table(workbook, "Distance Analysis", rows)

    def add_travel_sheet(self, workbook):
        rows = [("Process", "Time")]
        travel = self.report().get("analysis", {}).get("travel")
        for item in getattr(travel, "step_travels", []):
            rows.append((self.value(item, "step_name"), self.value(item, "travel_time")))
        self.write_table(workbook, "Travel Analysis", rows)

    def add_capacity_sheet(self, workbook):
        rows = [("Process", "Hourly", "Daily", "Monthly")]
        capacity = self.report().get("analysis", {}).get("capacity")
        for item in getattr(capacity, "step_capacities", []):
            rows.append((
                self.value(item, "step_name"),
                self.value(item, "hourly_capacity"),
                self.value(item, "daily_capacity"),
                self.value(item, "monthly_capacity"),
            ))
        self.write_table(workbook, "Capacity Analysis", rows)

    def add_utilization_sheet(self, workbook):
        rows = [("Department", "Capacity", "Utilization")]
        utilization = self.report().get("analysis", {}).get("utilization")
        for item in getattr(utilization, "step_utilizations", []):
            rows.append((
                self.value(item, "step_name"),
                self.value(item, "capacity"),
                self.value(item, "utilization"),
            ))
        self.write_table(workbook, "Utilization", rows)

    def add_cost_sheet(self, workbook):
        rows = [("Department", "Labour", "Machine", "Power", "Total")]
        cost = self.report().get("analysis", {}).get("cost")
        for item in getattr(cost, "step_costs", []):
            rows.append((
                self.value(item, "department"),
                self.value(item, "labour_cost"),
                self.value(item, "machine_cost"),
                self.value(item, "power_cost"),
                self.value(item, "total_cost"),
            ))
        self.write_table(workbook, "Cost Analysis", rows)

    def add_revision_history_sheet(self, workbook):
        rows = [
            ("Revision", "Description"),
            ("Rev 0.1", "Architecture Created"),
            ("Rev 0.2", "Geometry Added"),
            ("Rev 0.3", "Rendering Added"),
            ("Rev 0.4", "Analysis Framework Added"),
            ("Rev 0.5", "Excel Export Added"),
            ("Rev 0.6", "PDF Report Added"),
        ]
        self.write_table(workbook, "Revision History", rows)

    def add_factory_intelligence_sheets(self, workbook):
        fi = self.factory_intelligence_result
        if fi is None:
            return

        print("Excel Export")
        print("Factory Intelligence")
        print("Worksheets Added")
        print("6")
        print()

        self.add_factory_intelligence_sheet(workbook, fi)
        self.add_bottleneck_analysis_sheet(workbook, fi)
        self.add_capacity_planning_sheet(workbook, fi)
        self.add_layout_comparison_sheet(workbook, fi)
        self.add_scenario_analysis_sheet(workbook, fi)
        self.add_recommendations_sheet(workbook, fi)

        print("Excel Updated")
        print()

    def add_factory_intelligence_sheet(self, workbook, fi):
        rows = [
            ("Metric", "Value"),
            ("Factory Score", self._fi_number(fi, "factory_score")),
            ("Factory Readiness", self._fi_text(fi, "factory_readiness")),
            ("Primary Bottleneck", self._fi_text(self._fi_primary_bottleneck(fi), "department")),
            ("Best Layout", self._best_layout_name(fi)),
            ("Best Scenario", self._best_scenario_name(fi)),
            ("Recommendation Count", len(self._fi_recommendations(fi))),
        ]
        self.write_table(workbook, "Factory Intelligence", rows)

    def add_bottleneck_analysis_sheet(self, workbook, fi):
        analysis = self._fi_value(fi, "bottleneck_analysis")
        rows = [("Department", "Capacity", "Utilization", "Severity", "Reason")]

        for bottleneck in self._fi_bottlenecks(analysis):
            rows.append((
                self._fi_text(bottleneck, "department"),
                self._fi_number(bottleneck, "capacity"),
                self._fi_number(bottleneck, "utilization"),
                self._fi_text(bottleneck, "severity"),
                self._fi_text(bottleneck, "reason"),
            ))

        self.write_table(workbook, "Bottleneck Analysis", rows)

    def add_capacity_planning_sheet(self, workbook, fi):
        plan = self._fi_value(fi, "capacity_plan")
        rows = [("Department", "Current Capacity", "Required Capacity", "Additional Capacity", "Projected Utilization", "Status")]

        for requirement in self._fi_requirements(plan):
            rows.append((
                self._fi_text(requirement, "department"),
                self._fi_number(requirement, "current_capacity"),
                self._fi_number(requirement, "required_capacity"),
                self._fi_number(requirement, "additional_capacity"),
                self._fi_number(requirement, "utilization_after_expansion"),
                self._fi_text(requirement, "status"),
            ))

        self.write_table(workbook, "Capacity Planning", rows)

    def add_layout_comparison_sheet(self, workbook, fi):
        comparison = self._fi_value(fi, "layout_comparison")
        rows = [(
            "Rank",
            "Layout",
            "Overall Score",
            "Capacity Score",
            "Travel Score",
            "Cost Score",
            "Expandability Score",
            "Safety Score",
            "Utility Score",
        )]

        for score in self._fi_layout_rankings(comparison):
            rows.append((
                self._fi_number(score, "rank"),
                self._fi_text(score, "layout_name"),
                self._fi_number(score, "overall_score"),
                self._fi_number(score, "capacity_score"),
                self._fi_number(score, "travel_score"),
                self._fi_number(score, "cost_score"),
                self._fi_number(score, "expandability_score"),
                self._fi_number(score, "safety_score"),
                self._fi_number(score, "utility_score"),
            ))

        self.write_table(workbook, "Layout Comparison", rows)

    def add_scenario_analysis_sheet(self, workbook, fi):
        comparison = self._fi_value(fi, "scenario_comparison")
        best_name = self._fi_text(comparison, "best_scenario")
        rows = [("Scenario", "Factory Capacity", "Capacity Gap", "Estimated Cost", "Estimated Travel", "Factory Ready")]

        scenarios = self._fi_scenarios(comparison)
        best_row_index = None
        for index, scenario in enumerate(scenarios, start=2):
            rows.append((
                self._fi_text(scenario, "scenario_name"),
                self._fi_number(scenario, "factory_capacity"),
                self._fi_number(scenario, "capacity_gap"),
                self._fi_number(scenario, "estimated_cost"),
                self._fi_number(scenario, "estimated_travel"),
                self._fi_text(scenario, "factory_ready"),
            ))
            if best_row_index is None and self._fi_text(scenario, "scenario_name") == best_name:
                best_row_index = index

        sheet = workbook.create_sheet("Scenario Analysis")
        self.write_rows(sheet, rows, header=True)
        if best_row_index is not None:
            self.highlight_row(sheet, best_row_index)

    def add_recommendations_sheet(self, workbook, fi):
        rows = [("FI ID", "Priority", "Severity", "Category", "Title", "Expected Benefit", "Source Engine")]
        for recommendation in self._fi_recommendations(fi):
            rows.append((
                self._fi_text(recommendation, "id"),
                self._fi_text(recommendation, "priority"),
                self._fi_text(recommendation, "severity"),
                self._fi_text(recommendation, "category"),
                self._fi_text(recommendation, "title"),
                self._fi_text(recommendation, "expected_benefit"),
                self._fi_text(recommendation, "source_engine"),
            ))
        self.write_table(workbook, "Recommendations", rows)

    def write_table(self, workbook, title, rows):
        sheet = workbook.create_sheet(title)
        self.write_rows(sheet, rows, header=True)

    def write_rows(self, sheet, rows, header=False):
        for row in rows:
            sheet.append(row)

        self.style_sheet(sheet, header=header)

    def style_sheet(self, sheet, header=False):
        header_fill = PatternFill("solid", fgColor="1F4E78")
        header_font = Font(color="FFFFFF", bold=True)
        border = Border(
            left=Side(style="thin", color="D9E2F3"),
            right=Side(style="thin", color="D9E2F3"),
            top=Side(style="thin", color="D9E2F3"),
            bottom=Side(style="thin", color="D9E2F3"),
        )

        sheet.freeze_panes = "A2"

        for row in sheet.iter_rows():
            for cell in row:
                cell.border = border
                cell.alignment = Alignment(vertical="top", wrap_text=True)

        if header and sheet.max_row >= 1:
            for cell in sheet[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(vertical="top", horizontal="center")

        for column_cells in sheet.columns:
            max_length = 0
            column_letter = column_cells[0].column_letter
            for cell in column_cells:
                value = "" if cell.value is None else str(cell.value)
                max_length = max(max_length, len(value))
            sheet.column_dimensions[column_letter].width = min(max(max_length + 2, 12), 42)

    def highlight_row(self, sheet, row_number):
        if row_number < 1 or row_number > sheet.max_row:
            return

        highlight_font = Font(bold=True)
        for cell in sheet[row_number]:
            cell.font = copy(highlight_font)

    def report(self):
        return getattr(self.project, "report", {})

    def repository(self):
        return self.report().get("repository", {})

    def value(self, source, *names):
        if source is None:
            return ""
        for name in names:
            value = getattr(source, name, None)
            if value is not None:
                return value
        return ""

    def number(self, value):
        if value in (None, ""):
            return 0.0
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    def _smart_config(self):
        return getattr(self.config, "smart_drawing", None)

    def _report_metrics_enabled(self):
        smart_config = self._smart_config()
        return bool(getattr(smart_config, "report_metrics", True)) if smart_config is not None else True

    def plot_size(self, plot):
        if plot is None:
            return ""
        return f"{plot.length_m} m x {plot.width_m} m"

    def format_money(self, value, compact=True):
        rupee = "\u20b9"
        if compact and abs(value) >= 10000000.0:
            return f"{rupee}{value / 10000000.0:.2f} Cr"
        if compact and abs(value) >= 100000.0:
            return f"{rupee}{value / 100000.0:.2f} lakh"
        return f"{rupee}{value:,.0f}"

    def has_factory_intelligence(self):
        return self._fi_value(self.factory_intelligence_result, "factory_score") is not None or self.factory_intelligence_result is not None

    def _fi_value(self, source, name):
        if source is None:
            return None
        if hasattr(source, name):
            return getattr(source, name)
        if isinstance(source, dict):
            return source.get(name)
        return None

    def _fi_text(self, source, name):
        value = self._fi_value(source, name)
        if value is None:
            return ""
        return str(value)

    def _fi_number(self, source, name):
        value = self._fi_value(source, name)
        if value in (None, ""):
            return 0
        try:
            number = float(value)
        except (TypeError, ValueError):
            return 0
        return int(number) if number.is_integer() else number

    def _fi_recommendations(self, fi):
        recommendations = self._fi_value(fi, "recommendations")
        if recommendations is None:
            return []
        if hasattr(recommendations, "recommendations"):
            recommendations = getattr(recommendations, "recommendations")
        elif isinstance(recommendations, dict):
            recommendations = recommendations.get("recommendations", [])
        return list(recommendations or [])

    def _fi_requirements(self, plan):
        if plan is None:
            return []
        requirements = self._fi_value(plan, "requirements")
        return list(requirements or [])

    def _fi_layout_rankings(self, comparison):
        if comparison is None:
            return []
        rankings = self._fi_value(comparison, "rankings")
        return list(rankings or [])

    def _fi_scenarios(self, comparison):
        if comparison is None:
            return []
        results = self._fi_value(comparison, "results")
        return list(results or [])

    def _fi_bottlenecks(self, analysis):
        if analysis is None:
            return []
        bottlenecks = []
        primary = self._fi_value(analysis, "primary")
        secondary = self._fi_value(analysis, "secondary")
        if primary is not None:
            bottlenecks.append(primary)
        if secondary is not None:
            bottlenecks.append(secondary)
        return bottlenecks

    def _fi_primary_bottleneck(self, fi):
        analysis = self._fi_value(fi, "bottleneck_analysis")
        return self._fi_value(analysis, "primary")

    def _best_layout_name(self, fi):
        comparison = self._fi_value(fi, "layout_comparison")
        rankings = self._fi_layout_rankings(comparison)
        if not rankings:
            return ""
        return self._fi_text(rankings[0], "layout_name")

    def _best_scenario_name(self, fi):
        comparison = self._fi_value(fi, "scenario_comparison")
        best_scenario = self._fi_text(comparison, "best_scenario")
        if best_scenario:
            return best_scenario
        results = self._fi_scenarios(comparison)
        if not results:
            return ""
        return self._fi_text(results[0], "scenario_name")
