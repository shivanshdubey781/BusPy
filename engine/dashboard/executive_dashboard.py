"""
-------------------------------------------------------
Executive Dashboard
-------------------------------------------------------
"""

from __future__ import annotations

from core.base_engine import BaseEngine
from core.config import Config


class ExecutiveDashboardEngine(BaseEngine):
    name = "Executive Dashboard"

    STATUS_LIGHTS = {
        "GOOD": "OK",
        "NORMAL": "OK",
        "HIGH": "WARN",
        "CRITICAL": "ALERT",
        "UNDERUTILIZED": "OK",
    }

    def __init__(self, project, smart_result=None, factory_intelligence_result=None):
        self.project = project
        self.smart_result = smart_result
        self.factory_intelligence_result = factory_intelligence_result
        self.config = Config().load()

    def execute(self, smart_result=None, factory_intelligence_result=None):
        if smart_result is not None:
            self.smart_result = smart_result
        if factory_intelligence_result is not None:
            self.factory_intelligence_result = factory_intelligence_result

        analysis = getattr(self.project, "analysis", {}) or {}
        distance = analysis.get("distance")
        travel = analysis.get("travel")
        capacity = analysis.get("capacity")
        utilization = analysis.get("utilization")
        cost = analysis.get("cost")

        project_name = self.get_project_name()
        target = self.value(utilization, "target_production") or self.value(cost, "target_production")
        factory_capacity = self.value(capacity, "monthly_capacity")
        reserve = (factory_capacity or 0) - (target or 0)
        peak_utilization = self.value(utilization, "peak_utilization")
        status = self.get_factory_status(peak_utilization)
        score = self.get_health_score(
            self.value(distance, "total_material_travel"),
            self.value(cost, "cost_per_bus"),
            peak_utilization,
        )
        traffic_light = self.STATUS_LIGHTS.get(status, "")

        dashboard = {
            "factory_status": status,
            "factory_capacity": factory_capacity or 0,
            "target": target or 0,
            "utilization": peak_utilization or 0,
            "travel": self.value(distance, "total_material_travel") or 0,
            "travel_time": self.value(travel, "total_travel_time") or 0,
            "cost_per_bus": self.value(cost, "cost_per_bus") or 0,
            "annual_cost": self.value(cost, "annual_cost") or 0,
            "bottleneck": self.value(capacity, "bottleneck_step") or "",
            "health_score": score,
        }

        self.print_dashboard(
            project_name=project_name,
            target=target or 0,
            factory_capacity=factory_capacity or 0,
            reserve=reserve,
            material_travel=self.value(distance, "total_material_travel") or 0,
            travel_time=self.value(travel, "total_travel_time") or 0,
            monthly_cost=self.value(cost, "monthly_operating_cost") or 0,
            annual_cost=self.value(cost, "annual_cost") or 0,
            cost_per_bus=self.value(cost, "cost_per_bus") or 0,
            bottleneck=self.value(capacity, "bottleneck_step") or "",
            highest_utilization=self.value(utilization, "peak_step") or "",
            peak_utilization=peak_utilization or 0,
            status=status,
            traffic_light=traffic_light,
            score=score,
        )

        smart_summary = None
        if self._dashboard_metrics_enabled() and self.smart_result is not None:
            if self._log_execution_enabled():
                print("Dashboard Metrics Enabled")
            smart_summary = self.print_smart_drawing_section(self.smart_result)
            dashboard["smart_drawing"] = smart_summary

        fi_summary = None
        if self.factory_intelligence_result is not None:
            fi_summary = self.print_factory_intelligence_section(self.factory_intelligence_result)
            dashboard["factory_intelligence"] = fi_summary

        return dashboard

    def get_project_name(self):
        project = getattr(self.project, "project", self.project)
        return (
            getattr(self.project, "name", None)
            or getattr(self.project, "project_name", None)
            or getattr(project, "name", None)
            or getattr(project, "project_name", "")
        )

    def get_factory_status(self, utilization):
        utilization = float(utilization or 0)
        if utilization > 90.0:
            return "CRITICAL"
        if utilization > 75.0:
            return "HIGH"
        if utilization > 50.0:
            return "GOOD"
        if utilization > 25.0:
            return "NORMAL"
        return "UNDERUTILIZED"

    def get_health_score(self, travel, cost_per_bus, utilization):
        travel = float(travel or 0)
        cost_per_bus = float(cost_per_bus or 0)
        utilization = float(utilization or 0)
        travel_penalty = min(travel / 100.0, 10.0)
        cost_penalty = min(cost_per_bus / 100000.0, 20.0)
        utilization_penalty = min(max(utilization - 50.0, 0.0) / 20.0, 10.0)
        score = 100.0 - travel_penalty - cost_penalty - utilization_penalty
        return max(0, min(100, round(score)))

    def print_dashboard(
        self,
        project_name,
        target,
        factory_capacity,
        reserve,
        material_travel,
        travel_time,
        monthly_cost,
        annual_cost,
        cost_per_bus,
        bottleneck,
        highest_utilization,
        peak_utilization,
        status,
        traffic_light,
        score,
    ):
        print("=" * 50)
        print("EXECUTIVE DASHBOARD")
        print("=" * 50)
        print()
        self.print_section("Project", project_name)
        self.print_section("Target Production", f"{target:.0f} buses/month")
        self.print_section("Factory Capacity", f"{factory_capacity:.0f} buses/month")
        self.print_section("Capacity Reserve", f"{reserve:.0f} buses/month")
        self.print_section("Material Travel", f"{material_travel:.2f} m")
        self.print_section("Travel Time", f"{travel_time:.2f} min")
        self.print_section("Monthly Operating Cost", self.format_money(monthly_cost))
        self.print_section("Annual Operating Cost", self.format_money(annual_cost))
        self.print_section("Operating Cost / Bus", self.format_money(cost_per_bus))
        self.print_section("Factory Bottleneck", bottleneck)
        self.print_section(
            "Highest Utilization",
            f"{highest_utilization}\n{float(peak_utilization):.0f} %",
        )
        self.print_section("Factory Status", f"{traffic_light} {status}")
        self.print_section("Factory Health", f"{score} /100", divider=False)
        print("=" * 50)

    def print_section(self, title, value, divider=True):
        print(title)
        print()
        print(value)
        print()
        if divider:
            print("-" * 50)
            print()

    def print_smart_drawing_section(self, smart_result):
        quality = getattr(smart_result, "quality", None)
        if quality is None:
            return None

        overall = self._quality_value(quality, "overall_score")
        readability = self._quality_value(quality, "readability_score")
        spacing = self._quality_value(quality, "spacing_score")
        dimension = self._quality_value(quality, "dimension_score")
        annotation = self._quality_value(quality, "annotation_score")
        status = self.get_quality_status(overall)

        print()
        print("-" * 50)
        print()
        print("Smart Drawing")
        print()
        print("Overall Quality")
        print()
        print(f"{overall:.0f} / 100")
        print()
        print("Readability")
        print()
        print(f"{readability:.0f}")
        print()
        print("Spacing")
        print()
        print(f"{spacing:.0f}")
        print()
        print("Dimension Quality")
        print()
        print(f"{dimension:.0f}")
        print()
        print("Annotation Quality")
        print()
        print(f"{annotation:.0f}")
        print()
        print("Status")
        print()
        print(status)
        print()
        print("-" * 50)
        print()
        print("Executive Dashboard")
        print("Smart Drawing Section")
        print("Added")
        print("Dashboard Complete")

        return {
            "overall_quality": overall,
            "readability": readability,
            "spacing": spacing,
            "dimension_quality": dimension,
            "annotation_quality": annotation,
            "status": status,
        }

    def print_factory_intelligence_section(self, factory_intelligence_result):
        print()
        print("=" * 50)
        print("FACTORY INTELLIGENCE")
        print("=" * 50)
        print()
        print("Factory Intelligence")
        print("Loaded")
        print()

        factory_score = self._factory_intelligence_value(factory_intelligence_result, "factory_score")
        factory_readiness = self._factory_intelligence_value(factory_intelligence_result, "factory_readiness")
        bottleneck_analysis = self._factory_intelligence_value(factory_intelligence_result, "bottleneck_analysis")
        layout_comparison = self._factory_intelligence_value(factory_intelligence_result, "layout_comparison")
        scenario_comparison = self._factory_intelligence_value(factory_intelligence_result, "scenario_comparison")
        recommendations = self._factory_intelligence_value(factory_intelligence_result, "recommendations")

        primary_bottleneck = self._factory_intelligence_value(bottleneck_analysis, "primary")
        best_layout = self._best_layout_name(layout_comparison)
        best_scenario = self._factory_intelligence_value(scenario_comparison, "best_scenario") or ""
        recommendation_items = self._recommendation_items(recommendations)
        recommendation_count = len(recommendation_items)

        print("Factory Score")
        print(f"{float(factory_score or 0):.0f}")
        print()
        print("Factory Readiness")
        print(factory_readiness or "")
        print()
        print("Primary Bottleneck")
        print(self._factory_intelligence_value(primary_bottleneck, "department") or "")
        print()
        print("Best Layout")
        print(best_layout)
        print()
        print("Best Scenario")
        print(best_scenario)
        print()
        print("Recommendation Count")
        print(f"{recommendation_count}")
        print()
        print("Recommendation Preview")
        print()

        for item in recommendation_items[:5]:
            print(f"{self._factory_intelligence_value(item, 'id')}")
            print(f"{self._factory_intelligence_value(item, 'title')}")
            print(f"{self._factory_intelligence_value(item, 'severity')}")
            print()

        print("Dashboard Updated")
        print()

        return {
            "factory_score": float(factory_score or 0),
            "factory_readiness": factory_readiness or "",
            "primary_bottleneck": self._factory_intelligence_value(primary_bottleneck, "department") or "",
            "best_layout": best_layout,
            "best_scenario": best_scenario,
            "recommendation_count": recommendation_count,
            "recommendation_preview": [
                {
                    "id": self._factory_intelligence_value(item, "id") or "",
                    "title": self._factory_intelligence_value(item, "title") or "",
                    "severity": self._factory_intelligence_value(item, "severity") or "",
                }
                for item in recommendation_items[:5]
            ],
        }

    def get_quality_status(self, score):
        score = float(score or 0)
        if score >= 95:
            return "EXCELLENT"
        if score >= 85:
            return "GOOD"
        if score >= 70:
            return "ACCEPTABLE"
        return "NEEDS REVIEW"

    def _quality_value(self, quality, name):
        value = getattr(quality, name, None)
        if value is None and isinstance(quality, dict):
            value = quality.get(name)
        return float(value or 0)

    def _best_layout_name(self, layout_comparison):
        rankings = self._factory_intelligence_value(layout_comparison, "rankings") or ()
        if not rankings:
            return ""
        return str(self._factory_intelligence_value(rankings[0], "layout_name") or "")

    def _recommendation_items(self, recommendations):
        if recommendations is None:
            return []
        if isinstance(recommendations, dict):
            recommendations = recommendations.get("recommendations", [])
        elif hasattr(recommendations, "recommendations"):
            recommendations = getattr(recommendations, "recommendations")
        return list(recommendations or [])

    def _factory_intelligence_value(self, source, name):
        if source is None:
            return None
        if hasattr(source, name):
            return getattr(source, name)
        if isinstance(source, dict):
            return source.get(name)
        return None

    def format_money(self, value):
        value = float(value or 0)
        if abs(value) >= 10000000.0:
            return f"INR {value / 10000000.0:.2f} Cr"
        if abs(value) >= 100000.0:
            return f"INR {value / 100000.0:.2f} lakh"
        return f"INR {value:,.2f}"

    def value(self, source, name):
        if source is None:
            return None
        if hasattr(source, name):
            return getattr(source, name)
        if isinstance(source, dict):
            return source.get(name)
        return None

    def _smart_config(self):
        return getattr(self.config, "smart_drawing", None)

    def _dashboard_metrics_enabled(self):
        smart_config = self._smart_config()
        return bool(getattr(smart_config, "dashboard_metrics", True)) if smart_config is not None else True

    def _log_execution_enabled(self):
        smart_config = self._smart_config()
        return bool(getattr(smart_config, "log_execution", True)) if smart_config is not None else True
