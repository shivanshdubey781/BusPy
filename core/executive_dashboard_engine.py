"""
-------------------------------------------------------
Executive Dashboard Engine
-------------------------------------------------------
"""

from core.base_engine import BaseEngine


class ExecutiveDashboardEngine(BaseEngine):
    name = "Executive Dashboard"

    STATUS_LIGHTS = {
        "GOOD": "\U0001f7e2",
        "NORMAL": "\U0001f7e1",
        "HIGH": "\U0001f7e0",
        "CRITICAL": "\U0001f534",
        "UNDERUTILIZED": "\U0001f7e1",
    }

    def __init__(self, project):
        self.project = project

    def execute(self):
        analysis = self.project.analysis
        distance = analysis["distance"]
        travel = analysis["travel"]
        capacity = analysis["capacity"]
        utilization = analysis["utilization"]
        cost = analysis["cost"]

        project_name = self.get_project_name()
        target = utilization.target_production or cost.target_production
        factory_capacity = capacity.monthly_capacity
        reserve = factory_capacity - target
        peak_utilization = utilization.peak_utilization
        status = self.get_factory_status(peak_utilization)
        score = self.get_health_score(
            distance.total_material_travel,
            cost.cost_per_bus,
            peak_utilization,
        )
        traffic_light = self.STATUS_LIGHTS.get(status, "")

        dashboard = {
            "factory_status": status,
            "factory_capacity": factory_capacity,
            "target": target,
            "utilization": peak_utilization,
            "travel": distance.total_material_travel,
            "travel_time": travel.total_travel_time,
            "cost_per_bus": cost.cost_per_bus,
            "annual_cost": cost.annual_cost,
            "bottleneck": capacity.bottleneck_step,
            "health_score": score,
        }
        analysis["dashboard"] = dashboard

        self.print_dashboard(
            project_name=project_name,
            target=target,
            factory_capacity=factory_capacity,
            reserve=reserve,
            material_travel=distance.total_material_travel,
            travel_time=travel.total_travel_time,
            monthly_cost=cost.monthly_operating_cost,
            annual_cost=cost.annual_cost,
            cost_per_bus=cost.cost_per_bus,
            bottleneck=capacity.bottleneck_step,
            highest_utilization=utilization.peak_step,
            peak_utilization=peak_utilization,
            status=status,
            traffic_light=traffic_light,
            score=score,
        )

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
            f"{highest_utilization}\n{peak_utilization:.0f} %",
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

    def format_money(self, value):
        rupee = "\u20b9"
        if abs(value) >= 10000000.0:
            return f"{rupee}{value / 10000000.0:.2f} Cr"
        if abs(value) >= 100000.0:
            return f"{rupee}{value / 100000.0:.2f} lakh"
        return f"{rupee}{value:,.2f}"
