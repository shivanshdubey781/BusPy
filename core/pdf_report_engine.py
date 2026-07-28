"""
-------------------------------------------------------
PDF Report Engine
-------------------------------------------------------
"""

from datetime import datetime
from pathlib import Path

from core.base_engine import BaseEngine
from core.config import Config
from engine.reporting.report_engine import ReportEngine


class PdfReportEngine(BaseEngine):
    name = "PDF Report Engine"

    def __init__(self, project, factory_intelligence_result=None):
        self.project = project
        self.factory_intelligence_result = factory_intelligence_result
        self.output_file = Path("output") / "Engineering_Report.pdf"
        self.story = []
        self.styles = None
        self.doc = None
        self.config = Config().load()

    def execute(self, factory_intelligence_result=None):
        if factory_intelligence_result is not None:
            self.factory_intelligence_result = factory_intelligence_result

        print()
        print("PDF Report Engine")
        print("-------------------------------")

        self.save()

        print("PDF Engineering Report Created.")
        return self.output_file

    def save(self):
        self.output_file.parent.mkdir(exist_ok=True)

        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
            from reportlab.lib.units import mm
            from reportlab.platypus import SimpleDocTemplate
        except ImportError as exc:
            raise RuntimeError(
                "ReportLab is required for PDF export. Install it with "
                "`pip install reportlab`."
            ) from exc

        self.colors = colors
        self.mm = mm
        self.styles = getSampleStyleSheet()
        self.styles.add(ParagraphStyle(
            name="CoverTitle",
            parent=self.styles["Title"],
            fontSize=22,
            leading=28,
            alignment=1,
            textColor=colors.HexColor("#17365D"),
            spaceAfter=18,
        ))
        self.styles.add(ParagraphStyle(
            name="CoverSubtitle",
            parent=self.styles["Heading1"],
            fontSize=16,
            leading=22,
            alignment=1,
            textColor=colors.HexColor("#1F4E78"),
            spaceAfter=14,
        ))
        self.styles.add(ParagraphStyle(
            name="SectionTitle",
            parent=self.styles["Heading1"],
            fontSize=15,
            leading=18,
            textColor=colors.HexColor("#1F4E78"),
            spaceBefore=8,
            spaceAfter=8,
        ))
        self.styles.add(ParagraphStyle(
            name="Small",
            parent=self.styles["BodyText"],
            fontSize=8,
            leading=10,
        ))

        self.doc = SimpleDocTemplate(
            str(self.output_file),
            pagesize=A4,
            rightMargin=16 * mm,
            leftMargin=16 * mm,
            topMargin=14 * mm,
            bottomMargin=14 * mm,
            title="Engineering Report",
            author="Crestview Corporate Consultancy Pvt Ltd",
        )
        self.story = []

        self.build_cover()
        self.build_table_of_contents()
        self.build_summary()
        self.build_factory_intelligence()
        self.build_project()
        self.build_buildings()
        self.build_departments()
        self.build_machines()
        self.build_utilities()
        self.build_process()
        self.build_analysis()
        self.build_optimization()
        self.build_dashboard()
        self.build_smart_drawing()
        self.build_layout()
        self.build_revision()

        self.doc.build(
            self.story,
            onFirstPage=self.add_page_frame,
            onLaterPages=self.add_page_frame,
        )
        return self.output_file

    def build_cover(self):
        from reportlab.platypus import PageBreak, Paragraph, Spacer, Table, TableStyle

        project = self.report().get("project", {})
        drawing = self.report().get("drawing", {})
        project_name = project.get("name") or "Integrated Commercial Vehicle Manufacturing & Mobility Solutions Park"
        client = project.get("client") or "Nuvo Bus Transit Systems Pvt Ltd"

        self.story.append(Spacer(1, 28 * self.mm))
        self.story.append(Paragraph("CRESTVIEW ENGINEERING PLATFORM", self.styles["CoverTitle"]))
        self.story.append(Paragraph("Engineering Report", self.styles["CoverSubtitle"]))
        self.story.append(Spacer(1, 16 * self.mm))
        self.story.append(Paragraph(project_name.replace("&", "&amp;"), self.styles["CoverSubtitle"]))
        self.story.append(Spacer(1, 18 * self.mm))

        cover_rows = [
            ("Client", client),
            ("Prepared By", "Crestview Corporate Consultancy Pvt Ltd"),
            ("Revision", drawing.get("revision", "1.0") or "1.0"),
            ("Date", datetime.now().strftime("%d %B %Y")),
        ]
        table = Table(cover_rows, colWidths=[38 * self.mm, 112 * self.mm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), self.colors.HexColor("#D9E2F3")),
            ("TEXTCOLOR", (0, 0), (0, -1), self.colors.HexColor("#17365D")),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, self.colors.HexColor("#9EADCC")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))
        self.story.append(table)
        self.story.append(PageBreak())

    def build_table_of_contents(self):
        from reportlab.platypus import PageBreak, Paragraph

        sections = [
            self.section_title(1, "Executive Summary"),
        ]
        if self.has_factory_intelligence():
            sections.append(self.section_title_fixed(2, "Factory Intelligence"))
        sections.extend([
            self.section_title(2, "Project Information"),
            self.section_title(3, "Buildings"),
            self.section_title(4, "Departments"),
            self.section_title(5, "Machines"),
            self.section_title(6, "Utilities"),
            self.section_title(7, "Production Process"),
            self.section_title(8, "Factory Analysis"),
            self.section_title(9, "Factory Optimization"),
            self.section_title(10, "Executive Dashboard"),
            self.section_title_letter(10, "A", "Smart Drawing Analysis"),
            self.section_title(11, "Drawing"),
            self.section_title(12, "Revision History"),
        ])
        self.heading("Table of Contents")
        for section in sections:
            self.story.append(Paragraph(section, self.styles["BodyText"]))
        self.story.append(PageBreak())

    def build_summary(self):
        self.heading(self.section_title(1, "Executive Summary"))
        dashboard = self.report().get("dashboard", {})
        analysis = self.report().get("analysis", {})
        cost = analysis.get("cost")
        capacity = analysis.get("capacity")

        status = dashboard.get("status") or self.health_status(dashboard.get("health_score", 0))
        rows = [
            ("Factory Capacity", f"{dashboard.get('factory_capacity', 0):.0f} buses/month"),
            ("Target", f"{dashboard.get('target', 0)} buses/month"),
            ("Factory Health", f"{dashboard.get('health_score', 0)}/100"),
            ("Status", status),
            ("Bottleneck", dashboard.get("bottleneck", self.value(capacity, "bottleneck_step"))),
            ("Monthly Operating Cost", self.format_money(self.value(cost, "monthly_operating_cost"))),
            ("Annual Cost", self.format_money(dashboard.get("annual_cost", self.value(cost, "annual_cost")))),
        ]
        self.story.append(self.kv_table(rows))
        self.page_break()

    def build_factory_intelligence(self):
        fi = self.factory_intelligence_result
        if fi is None:
            return

        print("Factory Intelligence")
        print("Added")
        print()

        recommendation_count = len(self._fi_recommendations(fi))
        preview_count = min(10, recommendation_count)
        print("Recommendation Count")
        print(f"{preview_count}")
        print()

        self.heading(self.section_title_fixed(2, "Factory Intelligence"))

        self.subheading("1 Executive Summary")
        self.story.append(self.kv_table([
            ("Factory Score", f"{self._fi_number(fi, 'factory_score'):.0f}"),
            ("Factory Readiness", self._fi_text(fi, "factory_readiness")),
            ("Primary Bottleneck", self._fi_text(self._fi_primary_bottleneck(fi), "department")),
            ("Best Layout", self._fi_best_layout(fi)),
            ("Best Scenario", self._fi_best_scenario(fi)),
        ]))

        self.subheading("2 Bottleneck Analysis")
        bottleneck = self._fi_primary_bottleneck(fi)
        self.story.append(self.kv_table([
            ("Primary Bottleneck", self._fi_text(bottleneck, "department")),
            ("Severity", self._fi_text(bottleneck, "severity")),
            ("Factory Capacity", f"{self._fi_number(self._fi_value(fi, 'capacity_plan'), 'current_factory_capacity'):.0f} buses/month"),
        ]))

        self.subheading("3 Capacity Planning")
        capacity_plan = self._fi_value(fi, "capacity_plan")
        self.story.append(self.kv_table([
            ("Target Production", f"{self._fi_number(capacity_plan, 'target_production'):.0f} buses/month"),
            ("Current Capacity", f"{self._fi_number(capacity_plan, 'current_factory_capacity'):.0f} buses/month"),
            ("Capacity Gap", f"{self._fi_number(capacity_plan, 'capacity_gap'):.0f} buses/month"),
            ("Factory Ready", "YES" if bool(self._fi_value(capacity_plan, 'achievable')) else "NO"),
        ]))

        self.subheading("4 Layout Comparison")
        layout_comparison = self._fi_value(fi, "layout_comparison")
        rankings = list(self._fi_rankings(layout_comparison))
        ranking_rows = [("Rank", "Layout", "Overall Score")]
        for item in rankings[:5]:
            ranking_rows.append((
                self._fi_rank(item),
                self._fi_text(item, "layout_name"),
                f"{self._fi_number(item, 'overall_score'):.0f}",
            ))
        self.story.append(self.kv_table([
            ("Recommended Layout", self._fi_best_layout(fi)),
            ("Overall Score", f"{self._fi_number(rankings[0], 'overall_score'):.0f}" if rankings else "0"),
        ]))
        self.story.append(self.data_table(ranking_rows))

        self.subheading("5 Scenario Analysis")
        scenario_comparison = self._fi_value(fi, "scenario_comparison")
        best_result = self._fi_best_scenario_result(scenario_comparison)
        self.story.append(self.kv_table([
            ("Best Scenario", self._fi_best_scenario(fi)),
            ("Factory Ready", "YES" if bool(self._fi_value(best_result, "factory_ready")) else "NO"),
            ("Estimated Capacity", f"{self._fi_number(best_result, 'factory_capacity'):.0f} buses/month"),
            ("Estimated Cost", self.format_money(self._fi_value(best_result, "estimated_cost"))),
            ("Estimated Travel", f"{self._fi_number(best_result, 'estimated_travel'):.0f} m"),
        ]))

        self.subheading("6 Engineering Recommendations")
        rec_rows = [("FI ID", "Priority", "Title", "Category", "Source Engine")]
        for item in self._fi_recommendations(fi)[:10]:
            rec_rows.append((
                self._fi_text(item, "id"),
                self._fi_text(item, "priority"),
                self._fi_text(item, "title"),
                self._fi_text(item, "category"),
                self._fi_text(item, "source_engine"),
            ))
        self.story.append(self.data_table(rec_rows))
        self.page_break()
        print("PDF Updated")
        print()

    def build_project(self):
        self.heading(self.section_title(2, "Project Information"))
        project = self.report().get("project", {})
        repo = self.repository()
        plot = getattr(self.project, "plot", None)
        rows = [
            ("Project", project.get("name", "")),
            ("Client", project.get("client", "")),
            ("Location", project.get("location", "")),
            ("Plot Area", self.plot_area(plot)),
            ("Buildings", len(repo.get("buildings", []))),
            ("Departments", len(repo.get("departments", []))),
            ("Machines", len(repo.get("machines", []))),
            ("Utilities", len(repo.get("utilities", []))),
        ]
        self.story.append(self.kv_table(rows))
        self.page_break()

    def build_buildings(self):
        rows = [("ID", "Name", "Length m", "Width m", "Area sqm")]
        for item in self.repository().get("buildings", []):
            length = self.value(item, "length_m")
            width = self.value(item, "width_m")
            rows.append((
                self.value(item, "building_id"),
                self.value(item, "name"),
                length,
                width,
                length * width if length and width else "",
            ))
        self.table_section(self.section_title(3, "Buildings"), rows)

    def build_departments(self):
        rows = [("ID", "Name", "Code", "Head")]
        for item in self.repository().get("departments", []):
            rows.append((
                self.value(item, "department_id"),
                self.value(item, "name"),
                self.value(item, "code"),
                self.value(item, "head"),
            ))
        self.table_section(self.section_title(4, "Departments"), rows)

    def build_machines(self):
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
        self.table_section(self.section_title(5, "Machines"), rows)

    def build_utilities(self):
        rows = [("ID", "Code", "Name", "Category", "Capacity")]
        for item in self.repository().get("utilities", []):
            rows.append((
                self.value(item, "utility_id"),
                self.value(item, "code"),
                self.value(item, "name"),
                self.value(item, "category"),
                self.value(item, "capacity"),
            ))
        self.table_section(self.section_title(6, "Utilities"), rows)

    def build_process(self):
        rows = [("Step", "Process", "From", "To")]
        flow_steps = getattr(self.project, "flow_steps", None)
        if flow_steps is None:
            flow_steps = self.repository().get("production_process", [])
        for item in flow_steps:
            rows.append((
                self.value(item, "sequence", "step_number"),
                self.value(item, "name", "step_name"),
                self.value(item, "from_department", "source_department"),
                self.value(item, "to_department", "destination_department"),
            ))
        self.table_section(self.section_title(7, "Production Process"), rows)

    def build_analysis(self):
        self.heading(self.section_title(8, "Factory Analysis"))
        analysis = self.report().get("analysis", {})
        distance = analysis.get("distance")
        travel = analysis.get("travel")
        capacity = analysis.get("capacity")
        utilization = analysis.get("utilization")
        cost = analysis.get("cost")

        self.subheading("Distance Analysis")
        self.story.append(self.kv_table([
            ("Total Material Travel", f"{self.number(self.value(distance, 'total_material_travel')):.2f} m"),
            ("Calculated", self.value(distance, "calculated")),
        ]))
        self.story.append(self.data_table(
            [("Step", "Process", "From", "To", "Distance m")]
            + [(
                self.value(item, "step_number"),
                self.value(item, "step_name"),
                self.value(item, "source_department"),
                self.value(item, "destination_department"),
                f"{self.number(self.value(item, 'distance')):.2f}",
            ) for item in getattr(distance, "step_distances", [])]
        ))

        self.subheading("Travel Analysis")
        self.story.append(self.kv_table([
            ("Total Travel Time", f"{self.number(self.value(travel, 'total_travel_time')):.2f} min"),
            ("Total Travel Cost", self.format_money(self.value(travel, "total_travel_cost"))),
        ]))

        self.subheading("Capacity Analysis")
        self.story.append(self.kv_table([
            ("Factory Capacity", f"{self.number(self.value(capacity, 'monthly_capacity')):.0f} buses/month"),
            ("Bottleneck", self.value(capacity, "bottleneck_step")),
            ("Bottleneck Machine", self.value(capacity, "bottleneck_machine")),
        ]))

        self.subheading("Utilization Analysis")
        self.story.append(self.kv_table([
            ("Target Production", self.value(utilization, "target_production")),
            ("Peak Step", self.value(utilization, "peak_step")),
            ("Peak Utilization", f"{self.number(self.value(utilization, 'peak_utilization')):.2f}%"),
            ("Peak Status", self.value(utilization, "peak_status")),
        ]))

        self.subheading("Cost Analysis")
        self.story.append(self.kv_table([
            ("Monthly Operating Cost", self.format_money(self.value(cost, "monthly_operating_cost"))),
            ("Annual Cost", self.format_money(self.value(cost, "annual_cost"))),
            ("Cost per Bus", self.format_money(self.value(cost, "cost_per_bus"), compact=False)),
            ("Most Expensive Stage", self.value(cost, "most_expensive_stage")),
        ]))
        self.page_break()

    def build_dashboard(self):
        self.heading(self.section_title(10, "Executive Dashboard"))
        dashboard = self.report().get("dashboard", {})
        rows = [("KPI", "Value")]
        for key, value in dashboard.items():
            rows.append((self.titleize(key), self.format_dashboard_value(key, value)))
        self.story.append(self.data_table(rows))
        self.page_break()

    def build_smart_drawing(self):
        if not self._report_metrics_enabled():
            return

        smart = self.report().get("smart_drawing", {})
        if not smart:
            return

        self.heading(self.section_title_letter(10, "A", "Smart Drawing Analysis"))
        rows = [
            ("Overall Quality", f"{self.number(smart.get('overall_quality')):.0f} / 100"),
            ("Readability", f"{self.number(smart.get('readability')):.0f}"),
            ("Spacing", f"{self.number(smart.get('spacing')):.0f}"),
            ("Dimension Quality", f"{self.number(smart.get('dimension_quality')):.0f}"),
            ("Annotation Quality", f"{self.number(smart.get('annotation_quality')):.0f}"),
            ("Status", smart.get("status", ReportEngine.get_quality_status(smart.get("overall_quality", 0)))),
        ]
        self.story.append(self.kv_table(rows))

        recommendations = smart.get("recommendations", []) or ["Drawing already optimized"]
        self.subheading("Recommendations")
        rec_rows = [("Recommendation",)] + [(item,) for item in recommendations]
        self.story.append(self.data_table(rec_rows))
        self.page_break()

    def build_layout(self):
        from reportlab.platypus import Paragraph, Spacer

        self.heading(self.section_title(11, "Drawing"))
        drawing = self.report().get("drawing", {})
        self.story.append(self.kv_table([
            ("Drawing Name", drawing.get("name", "")),
            ("Drawing No", drawing.get("drawing_no", "")),
            ("Revision", drawing.get("revision", "")),
            ("Scale", drawing.get("scale", "")),
            ("Sheet", drawing.get("sheet", "")),
            ("Source File", drawing.get("file", "")),
        ]))
        self.story.append(Spacer(1, 6 * self.mm))

        image_path = self.layout_image_path(drawing.get("file", ""))
        if image_path and image_path.suffix.lower() in {".png", ".jpg", ".jpeg"}:
            self.story.append(self.image_flowable(image_path))
        elif image_path and image_path.suffix.lower() == ".svg":
            svg = self.svg_flowable(image_path)
            if svg is not None:
                self.story.append(svg)
            else:
                self.story.append(Paragraph(
                    "Plant layout source is available as SVG. Install svglib to embed SVG directly.",
                    self.styles["BodyText"],
                ))
        else:
            self.story.append(Paragraph("Plant layout image was not found.", self.styles["BodyText"]))
        self.page_break()

    def build_revision(self):
        rows = [
            ("Revision", "Description"),
            ("Rev 0.1", "Architecture"),
            ("Rev 0.2", "Geometry"),
            ("Rev 0.3", "Rendering"),
            ("Rev 0.4", "Analysis"),
            ("Rev 0.5", "Excel Export"),
            ("Rev 0.6", "PDF Report"),
        ]
        self.table_section(self.section_title(12, "Revision History"), rows, page_break=False)

    def build_optimization(self):
        optimization = self.report().get("analysis", {}).get("optimization", {})
        if not optimization:
            return

        self.heading(self.section_title(9, "Factory Optimization"))
        dashboard = optimization.get("dashboard", {})
        self.story.append(self.kv_table([
            ("Current Layout Score", f"{dashboard.get('current_score', 0)} / 100"),
            ("Optimized Layout Score", f"{dashboard.get('optimized_score', 0)} / 100"),
            ("Improvement", f"+{dashboard.get('improvement', 0)}"),
            ("Travel Reduction", self.optimization_travel_reduction(optimization)),
            ("Utility Saving", f"{dashboard.get('utility_saving_percent', 0):.1f}%"),
            ("Capacity Increase", f"{optimization.get('process', {}).get('capacity_increase_percent', 0):.1f}%"),
            ("Estimated Cost Saving", self.format_money(dashboard.get("estimated_cost_saving", 0))),
        ]))

        self.subheading("Alternatives")
        rows = [("Alternative", "Score", "Travel m", "Capacity")]
        for candidate in optimization.get("candidates", []):
            rows.append((
                candidate.get("name", ""),
                candidate.get("score", ""),
                f"{candidate.get('travel', 0):.1f}",
                f"{candidate.get('capacity', 0):.0f} buses/month",
            ))
        self.story.append(self.data_table(rows))

        self.subheading("Recommendations")
        rows = [("Recommendation", "Reason", "Benefit", "Savings")]
        for item in optimization.get("recommendations", []):
            rows.append((
                item.get("title", ""),
                item.get("reason", ""),
                item.get("benefit", ""),
                item.get("savings", ""),
            ))
        self.story.append(self.data_table(rows))
        self.page_break()

    def table_section(self, title, rows, page_break=True):
        self.heading(title)
        self.story.append(self.data_table(rows))
        if page_break:
            self.page_break()

    def heading(self, text):
        from reportlab.platypus import Paragraph

        self.story.append(Paragraph(text, self.styles["SectionTitle"]))

    def subheading(self, text):
        from reportlab.platypus import Paragraph, Spacer

        self.story.append(Spacer(1, 4 * self.mm))
        self.story.append(Paragraph(text, self.styles["Heading3"]))

    def page_break(self):
        from reportlab.platypus import PageBreak

        self.story.append(PageBreak())

    def kv_table(self, rows):
        return self.data_table([("Field", "Value")] + rows, col_widths=[52 * self.mm, 112 * self.mm])

    def data_table(self, rows, col_widths=None):
        from reportlab.platypus import Paragraph, Table, TableStyle

        if not rows:
            rows = [("No data",)]
        converted = []
        for row in rows:
            converted.append([
                Paragraph(self.clean_cell(value), self.styles["Small"])
                for value in row
            ])
        if col_widths is None:
            usable_width = 164 * self.mm
            col_widths = [usable_width / len(rows[0])] * len(rows[0])

        table = Table(converted, colWidths=col_widths, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), self.colors.HexColor("#1F4E78")),
            ("TEXTCOLOR", (0, 0), (-1, 0), self.colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.25, self.colors.HexColor("#C7D4EA")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [self.colors.white, self.colors.HexColor("#F7F9FC")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        return table

    def image_flowable(self, path):
        from reportlab.platypus import Image

        image = Image(str(path))
        max_width = 164 * self.mm
        max_height = 220 * self.mm
        ratio = min(max_width / image.imageWidth, max_height / image.imageHeight)
        image.drawWidth = image.imageWidth * ratio
        image.drawHeight = image.imageHeight * ratio
        return image

    def svg_flowable(self, path):
        try:
            from reportlab.graphics import renderPDF
            from reportlab.platypus import Flowable
            from svglib.svglib import svg2rlg
        except ImportError:
            return None

        drawing = svg2rlg(str(path))
        if drawing is None:
            return None

        class SvgDrawing(Flowable):
            def __init__(self, svg_drawing, max_width, max_height):
                super().__init__()
                self.svg_drawing = svg_drawing
                self.scale_factor = min(
                    max_width / svg_drawing.width,
                    max_height / svg_drawing.height,
                )
                self.width = svg_drawing.width * self.scale_factor
                self.height = svg_drawing.height * self.scale_factor

            def draw(self):
                self.canv.saveState()
                self.canv.scale(self.scale_factor, self.scale_factor)
                renderPDF.draw(self.svg_drawing, self.canv, 0, 0)
                self.canv.restoreState()

        return SvgDrawing(drawing, 164 * self.mm, 220 * self.mm)

    def layout_image_path(self, source):
        if not source:
            return None
        path = Path(source)
        if path.exists():
            return path
        png = path.with_suffix(".png")
        if png.exists():
            return png
        return path if path.exists() else None

    def add_page_frame(self, canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(self.colors.HexColor("#9EADCC"))
        canvas.setLineWidth(0.5)
        canvas.line(doc.leftMargin, 12 * self.mm, doc.pagesize[0] - doc.rightMargin, 12 * self.mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(self.colors.HexColor("#666666"))
        canvas.drawString(doc.leftMargin, 8 * self.mm, "Crestview Engineering Platform")
        canvas.drawRightString(
            doc.pagesize[0] - doc.rightMargin,
            8 * self.mm,
            f"Page {doc.page}",
        )
        canvas.restoreState()

    def report(self):
        return getattr(self.project, "report", {})

    def has_factory_intelligence(self):
        return self.factory_intelligence_result is not None

    def section_number(self, number):
        return number + (1 if self.has_factory_intelligence() and number >= 2 else 0)

    def section_title(self, number, label):
        return f"{self.section_number(number)} {label}"

    def section_title_fixed(self, number, label):
        return f"{number} {label}"

    def section_title_letter(self, number, suffix, label):
        return f"{self.section_number(number)}{suffix} {label}"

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
        return self.number(value)

    def _fi_primary_bottleneck(self, fi):
        return self._fi_value(fi, "bottleneck_analysis") and self._fi_value(self._fi_value(fi, "bottleneck_analysis"), "primary")

    def _fi_best_layout(self, fi):
        comparison = self._fi_value(fi, "layout_comparison")
        rankings = self._fi_rankings(comparison)
        if not rankings:
            return ""
        return self._fi_text(rankings[0], "layout_name")

    def _fi_best_scenario(self, fi):
        comparison = self._fi_value(fi, "scenario_comparison")
        best = self._fi_best_scenario_result(comparison)
        return self._fi_text(best, "scenario_name")

    def _fi_best_scenario_result(self, comparison):
        if comparison is None:
            return None
        results = self._fi_value(comparison, "results") or ()
        return results[0] if results else None

    def _fi_rankings(self, comparison):
        if comparison is None:
            return ()
        return self._fi_value(comparison, "rankings") or ()

    def _fi_rank(self, item):
        value = self._fi_value(item, "rank")
        try:
            return int(value or 0)
        except (TypeError, ValueError):
            return 0

    def _fi_recommendations(self, fi):
        recommendations = self._fi_value(fi, "recommendations")
        if recommendations is None:
            return []
        if hasattr(recommendations, "recommendations"):
            recommendations = getattr(recommendations, "recommendations")
        elif isinstance(recommendations, dict):
            recommendations = recommendations.get("recommendations", [])
        return list(recommendations or [])

    def repository(self):
        return self.report().get("repository", {})

    def value(self, source, *names):
        if source is None:
            return ""
        if isinstance(source, dict):
            for name in names:
                if name in source and source[name] is not None:
                    return source[name]
            return ""
        for name in names:
            value = getattr(source, name, None)
            if value is not None:
                return value
        return ""

    def plot_area(self, plot):
        if plot is None:
            return ""
        area = self.value(plot, "area_sqm")
        if area:
            return f"{area:,.0f} sqm"
        length = self.value(plot, "length_m")
        width = self.value(plot, "width_m")
        if length and width:
            return f"{length} m x {width} m"
        return ""

    def format_money(self, value, compact=True):
        value = self.number(value)
        prefix = "Rs."
        if compact and abs(value) >= 10000000.0:
            return f"{prefix} {value / 10000000.0:.2f} Cr"
        if compact and abs(value) >= 100000.0:
            return f"{prefix} {value / 100000.0:.2f} lakh"
        return f"{prefix} {value:,.0f}"

    def format_dashboard_value(self, key, value):
        if key in {"annual_cost", "cost_per_bus", "monthly_operating_cost"}:
            return self.format_money(value, compact=key != "cost_per_bus")
        if isinstance(value, float):
            return f"{value:.2f}"
        return value

    def optimization_travel_reduction(self, optimization):
        best = optimization.get("travel", {}).get("best", {})
        percent = self.number(best.get("travel_reduction_percent"))
        distance = self.number(best.get("travel_reduction"))
        return f"{percent:.1f}% ({distance:.1f} m)"

    def health_status(self, score):
        score = self.number(score)
        if score >= 90:
            return "GOOD"
        if score >= 75:
            return "WATCH"
        return "ATTENTION"

    def titleize(self, key):
        return str(key).replace("_", " ").title()

    def number(self, value):
        if value in (None, ""):
            return 0.0
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    def clean_cell(self, value):
        if value is None:
            return ""
        text = str(value)
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br/>")
        )

    def _smart_config(self):
        return getattr(self.config, "smart_drawing", None)

    def _report_metrics_enabled(self):
        smart_config = self._smart_config()
        return bool(getattr(smart_config, "report_metrics", True)) if smart_config is not None else True
