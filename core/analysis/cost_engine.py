"""
-------------------------------------------------------
Cost Engine
-------------------------------------------------------
"""

import time

from core.base_engine import BaseEngine
from models.analysis.step_cost import StepCost


class CostEngine(BaseEngine):
    name = "Cost"
    MONEY_LABEL_WIDTH = 22

    DEFAULT_COST_CONFIG = {
        "labour_rate_per_hour": 450.0,
        "power_rate_per_kwh": 8.5,
        "forklift_cost_per_hour": 900.0,
        "machine_running_cost_per_hour": 250.0,
        "overhead_per_month": 1500000.0,
        "maintenance_percent": 5.0,
    }

    DEFAULT_PLANT_CONFIG = {
        "shift_hours": 8.0,
        "working_days": 25.0,
        "productive_minutes": 500.0,
        "forklift_speed": 120.0,
    }

    def __init__(self, project):
        self.project = project

    @staticmethod
    def format_currency(value):
        return f"₹{value:,.2f}"

    def print_money(self, label, value, indent=""):
        print(f"{indent}{label:<{self.MONEY_LABEL_WIDTH}} : {self.format_currency(value)}")

    def execute(self):
        start_time = time.time()

        print()
        print("Cost Engine")
        print()

        analysis = self.project.analysis
        travel_result = analysis["travel"]
        capacity_result = analysis["capacity"]
        utilization_result = analysis["utilization"]

        if not travel_result.calculated:
            print("Travel Engine must run before Cost Engine.")
            return
        if not capacity_result.calculated:
            print("Capacity Engine must run before Cost Engine.")
            return
        if not utilization_result.calculated:
            print("Utilization Engine must run before Cost Engine.")
            return

        cost_config = self.get_config("cost_config", self.DEFAULT_COST_CONFIG)
        plant_config = self.get_config("plant_config", self.DEFAULT_PLANT_CONFIG)

        target_production = float(getattr(self.project, "production_target", 0.0))
        monthly_hours = float(plant_config["shift_hours"]) * float(plant_config["working_days"])
        forklift_speed = float(plant_config["forklift_speed"])

        travel_map = {step.step_number: step for step in travel_result.step_travels}
        utilization_map = {step.step_number: step for step in utilization_result.step_utilizations}

        total_operator_count = sum(
            machine.operator_count * machine.qty for machine in getattr(self.project, "machines", [])
        )
        total_machine_count = sum(
            machine.qty for machine in getattr(self.project, "machines", [])
        )
        total_power_kw = sum(
            machine.power_kw * machine.qty for machine in getattr(self.project, "machines", [])
        )

        total_utilization_weight = sum(
            step.utilization for step in utilization_map.values()
        )
        stage_count = max(len(analysis.capacity.step_capacities), 1)

        step_costs = []
        total_labour_cost = 0.0
        total_machine_cost = 0.0
        total_power_cost = 0.0
        total_material_handling_cost = 0.0

        print(f"Target Production : {target_production:.0f} buses/month")
        print()

        for capacity_step in capacity_result.step_capacities:
            travel_step = travel_map.get(capacity_step.step_number)
            utilization_step = utilization_map.get(capacity_step.step_number)

            utilization_percent = (
                utilization_step.utilization if utilization_step else 0.0
            )
            utilization_ratio = utilization_percent / 100.0

            stage_travel_cost = 0.0
            stage_travel_time = 0.0
            if travel_step:
                stage_travel_time = travel_step.travel_time
                stage_travel_cost = (
                    travel_step.distance / max(forklift_speed, 1.0)
                ) * float(cost_config["forklift_cost_per_hour"]) / 60.0

            if total_utilization_weight > 0:
                weight = utilization_percent / total_utilization_weight
            else:
                weight = 1.0 / stage_count

            overall_labour_cost = (
                total_operator_count
                * float(cost_config["labour_rate_per_hour"])
                * monthly_hours
            )

            overall_machine_cost = (
                total_machine_count
                * float(cost_config["machine_running_cost_per_hour"])
                * monthly_hours
            )

            overall_power_cost = (
                total_power_kw
                * float(cost_config["power_rate_per_kwh"])
                * monthly_hours
            )

            stage_labour_cost = overall_labour_cost * weight
            stage_machine_cost = overall_machine_cost * weight
            stage_power_cost = overall_power_cost * weight

            stage_available_capacity = (
                (utilization_step.available_capacity if utilization_step else 0.0)
            )

            stage_total_cost = (
                stage_travel_cost
                + stage_labour_cost
                + stage_machine_cost
                + stage_power_cost
            )

            step_costs.append(
                StepCost(
                    step_number=capacity_step.step_number,
                    step_name=capacity_step.step_name,
                    department=capacity_step.machine,
                    travel_cost=stage_travel_cost,
                    labour_cost=stage_labour_cost,
                    machine_cost=stage_machine_cost,
                    power_cost=stage_power_cost,
                    total_cost=stage_total_cost,
                    utilization=utilization_percent,
                    available_capacity=stage_available_capacity,
                )
            )

            total_labour_cost += stage_labour_cost
            total_machine_cost += stage_machine_cost
            total_power_cost += stage_power_cost
            total_material_handling_cost += stage_travel_cost

            print(f"{capacity_step.step_name}")
            self.print_money("Travel Cost", stage_travel_cost, indent="    ")
            self.print_money("Labour Cost", stage_labour_cost, indent="    ")
            self.print_money("Machine Running Cost", stage_machine_cost, indent="    ")
            self.print_money("Power Cost", stage_power_cost, indent="    ")
            print(f"    Utilization         : {utilization_percent:.1f} %")
            print(f"    Available Capacity  : {stage_available_capacity:.0f} buses/month")
            print()

        total_labour_cost = sum(step.labour_cost for step in step_costs)
        total_machine_cost = sum(step.machine_cost for step in step_costs)
        total_power_cost = sum(step.power_cost for step in step_costs)
        total_material_handling_cost = sum(step.travel_cost for step in step_costs)

        direct_cost = (
            total_labour_cost
            + total_machine_cost
            + total_power_cost
            + total_material_handling_cost
        )

        maintenance_cost = direct_cost * float(cost_config["maintenance_percent"]) / 100.0
        factory_overhead = float(cost_config["overhead_per_month"])
        monthly_operating_cost = direct_cost + maintenance_cost + factory_overhead
        cost_per_bus = 0.0 if target_production <= 0 else monthly_operating_cost / target_production
        annual_factory_cost = monthly_operating_cost * 12.0

        most_expensive_step = max(step_costs, key=lambda item: item.total_cost, default=None)
        most_expensive_stage = most_expensive_step.step_name if most_expensive_step else ""
        bottleneck = capacity_result.bottleneck_step

        result = analysis["cost"]
        result.step_costs = step_costs
        result.labour_cost = total_labour_cost
        result.machine_cost = total_machine_cost
        result.power_cost = total_power_cost
        result.utility_cost = 0.0
        result.material_handling_cost = total_material_handling_cost
        result.maintenance_cost = maintenance_cost
        result.factory_overhead = factory_overhead
        result.monthly_operating_cost = monthly_operating_cost
        result.production_cost = monthly_operating_cost
        result.cost_per_bus = cost_per_bus
        result.annual_factory_cost = annual_factory_cost
        result.annual_cost = annual_factory_cost
        result.most_expensive_stage = most_expensive_stage
        result.bottleneck = bottleneck
        result.target_production = target_production
        result.calculated = True
        result.calculation_time = time.time() - start_time
        analysis["cost"] = result

        print("-----------------------------")
        print("Monthly Cost Summary")
        print()
        self.print_money("Labour Cost", total_labour_cost)
        self.print_money("Machine Running Cost", total_machine_cost)
        self.print_money("Power Cost", total_power_cost)
        self.print_money("Material Handling", total_material_handling_cost)
        self.print_money("Maintenance", maintenance_cost)
        self.print_money("Factory Overheads", factory_overhead)
        print()
        self.print_money("Monthly Operating Cost", monthly_operating_cost)
        self.print_money("Cost per Bus", cost_per_bus)
        self.print_money("Annual Factory Cost", annual_factory_cost)
        print()
        print("-----------------------------")
        print(f"Most Expensive Stage : {most_expensive_stage}")
        print(f"Bottleneck           : {bottleneck}")
        print()
        return result

    def get_config(self, key, default):
        value = getattr(self.project, key, None)
        if value is None:
            return default
        merged = dict(default)
        merged.update(value)
        return merged
