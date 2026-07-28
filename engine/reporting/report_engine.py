"""
-------------------------------------------------------
Report Engine
-------------------------------------------------------
"""

from __future__ import annotations

from core.base_engine import BaseEngine
from core.config import Config


class ReportEngine(BaseEngine):
    name = "Report Engine"

    def __init__(self, project, smart_result=None):
        self.project = project
        self.smart_result = smart_result
        self.config = Config().load()

    def execute(self, smart_result=None):
        if smart_result is not None:
            self.smart_result = smart_result

        print()
        print("Report Engine")
        print("-------------------------------")

        self.project.report = {}

        self.collect_project()
        self.collect_repository()
        self.collect_analysis()
        self.collect_dashboard()
        self.collect_drawing()
        self.collect_smart_drawing()

        print()
        print("Engineering Report Ready.")
        return self.project.report

    def collect_project(self):
        print("Collecting Project...")

        project = self.get_project()
        plot = getattr(self.project, "plot", None)

        self.project.report["project"] = {
            "name": self.value(project, "name", "project_name"),
            "client": self.value(project, "client"),
            "location": self.value(project, "location"),
            "plot": self.value(plot, "number", "plot_number"),
        }

    def collect_repository(self):
        print("Collecting Repository...")

        self.project.report["repository"] = {
            "buildings": getattr(self.project, "buildings", []),
            "departments": getattr(self.project, "departments", []),
            "machines": getattr(self.project, "machines", []),
            "utilities": getattr(self.project, "utilities", []),
            "roads": getattr(self.project, "roads", []),
            "parking": getattr(self.project, "parkings", []),
            "production_process": getattr(self.project, "process_steps", []),
        }

    def collect_analysis(self):
        print("Collecting Analysis...")

        analysis = self.project.analysis
        self.project.report["analysis"] = {
            "distance": self.get_value(analysis, "distance"),
            "travel": self.get_value(analysis, "travel"),
            "capacity": self.get_value(analysis, "capacity"),
            "utilization": self.get_value(analysis, "utilization"),
            "cost": self.get_value(analysis, "cost"),
            "optimization": self.get_value(analysis, "optimization", default={}),
        }

    def collect_dashboard(self):
        print("Collecting Dashboard...")

        self.project.report["dashboard"] = self.get_value(self.project.analysis, "dashboard", default={})

    def collect_drawing(self):
        print("Collecting Drawing...")

        project = self.get_project()
        drawing = getattr(self.project, "drawing", {})

        self.project.report["drawing"] = {
            "name": drawing.get("name", "Factory GA"),
            "drawing_no": drawing.get("drawing_no", "GA-001"),
            "revision": drawing.get("revision", self.value(project, "revision")),
            "file": drawing.get("file", "output/ga001.svg"),
            "scale": drawing.get("scale", getattr(self.project, "geometry_scale", "")),
            "sheet": drawing.get("sheet", "A3"),
        }

    def collect_smart_drawing(self):
        if not self._report_metrics_enabled():
            return

        if self._log_execution_enabled():
            print("Report Metrics Enabled")

        print("Collecting Smart Drawing...")

        smart_summary = self.build_smart_drawing_summary(self.smart_result)
        if smart_summary is None:
            return

        self.project.report["smart_drawing"] = smart_summary
        print("Smart Drawing Section Added")

    def build_smart_drawing_summary(self, smart_result):
        if smart_result is None:
            return None

        quality = getattr(smart_result, "quality", None)
        if quality is None:
            return None

        recommendations = self.extract_recommendations(smart_result)
        overall = self.quality_value(quality, "overall_score")
        readability = self.quality_value(quality, "readability_score")
        spacing = self.quality_value(quality, "spacing_score")
        dimension = self.quality_value(quality, "dimension_score")
        annotation = self.quality_value(quality, "annotation_score")
        status = self.get_quality_status(overall)

        return {
            "overall_quality": overall,
            "readability": readability,
            "spacing": spacing,
            "dimension_quality": dimension,
            "annotation_quality": annotation,
            "status": status,
            "recommendations": recommendations,
        }

    @staticmethod
    def extract_recommendations(smart_result):
        quality = getattr(smart_result, "quality", None)
        if quality is None:
            return []
        recommendations = getattr(quality, "recommendations", None)
        if recommendations is None and isinstance(quality, dict):
            recommendations = quality.get("recommendations", [])
        if not recommendations:
            return ["Drawing already optimized"]
        return [str(item) for item in recommendations]

    @staticmethod
    def get_quality_status(score):
        score = float(score or 0)
        if score >= 95:
            return "EXCELLENT"
        if score >= 85:
            return "GOOD"
        if score >= 70:
            return "ACCEPTABLE"
        return "NEEDS REVIEW"

    @staticmethod
    def quality_value(quality, name):
        value = getattr(quality, name, None)
        if value is None and isinstance(quality, dict):
            value = quality.get(name)
        return float(value or 0)

    def get_project(self):
        return getattr(self.project, "project", self.project)

    def value(self, source, *names):
        if source is None:
            return ""
        if isinstance(source, dict):
            for name in names:
                value = source.get(name)
                if value is not None:
                    return value
            return ""
        for name in names:
            value = getattr(source, name, None)
            if value is not None:
                return value
        return ""

    def get_value(self, source, name, default=None):
        if source is None:
            return default
        if isinstance(source, dict):
            return source.get(name, default)
        return getattr(source, name, default)

    def _smart_config(self):
        return getattr(self.config, "smart_drawing", None)

    def _report_metrics_enabled(self):
        smart_config = self._smart_config()
        return bool(getattr(smart_config, "report_metrics", True)) if smart_config is not None else True

    def _log_execution_enabled(self):
        smart_config = self._smart_config()
        return bool(getattr(smart_config, "log_execution", True)) if smart_config is not None else True
