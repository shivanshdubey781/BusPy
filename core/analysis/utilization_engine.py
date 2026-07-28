"""
-------------------------------------------------------
Utilization Engine
-------------------------------------------------------
"""

import time

from core.base_engine import BaseEngine
from models.analysis.step_utilization import StepUtilization


class UtilizationEngine(BaseEngine):
    name = "Utilization"

    STATUS_RULES = (
        (30.0, "UNDERUTILIZED"),
        (60.0, "NORMAL"),
        (85.0, "BUSY"),
        (100.0, "CRITICAL"),
    )

    def __init__(self, project):
        self.project = project

    def execute(self):
        start_time = time.time()

        print()
        print("Utilization Engine")
        print()

        capacity_result = getattr(self.project, "capacity", None)
        if capacity_result is None:
            capacity_result = self.project.analysis.capacity

        if not capacity_result.calculated:
            print("Capacity Engine must run before Utilization Engine.")
            return

        target_production = float(getattr(self.project, "production_target", 0.0))
        self.project.analysis.utilization.target_production = target_production

        peak_step = ""
        peak_utilization = 0.0
        peak_status = ""

        print(f"Target Production : {target_production:.0f} buses/month")
        print()

        for step_capacity in capacity_result.step_capacities:
            reported_capacity = round(step_capacity.monthly_capacity)
            available_capacity = reported_capacity - target_production

            if reported_capacity > 0:
                utilization = (target_production / reported_capacity) * 100.0
            else:
                utilization = 0.0

            status = self.get_status(utilization)

            step_utilization = StepUtilization(
                step_number=step_capacity.step_number,
                step_name=step_capacity.step_name,
                capacity=reported_capacity,
                available_capacity=available_capacity,
                utilization=utilization,
                status=status,
            )

            self.project.analysis.utilization.step_utilizations.append(step_utilization)

            print(f"{step_capacity.step_name}")
            print(f"    Capacity    : {reported_capacity}")
            print(f"    Available Capacity : {available_capacity:.0f} buses/month")
            print(f"    Utilization : {utilization:.1f} %")
            print(f"    Status : {status}")
            print()

            if utilization > peak_utilization:
                peak_utilization = utilization
                peak_step = step_capacity.step_name
                peak_status = status

        self.project.analysis.utilization.peak_step = peak_step
        self.project.analysis.utilization.peak_utilization = peak_utilization
        self.project.analysis.utilization.peak_status = peak_status
        self.project.analysis.utilization.calculated = True
        self.project.analysis.utilization.calculation_time = time.time() - start_time

        print("-----------------------------")
        print("Peak Utilization")
        print()
        print(f"{peak_step}")
        print(f"{peak_utilization:.1f} %")
        print(f"Status : {peak_status}")
        print()
        return self.project.analysis.utilization

    def get_status(self, utilization):
        if utilization < 30.0:
            return "UNDERUTILIZED"
        if utilization < 60.0:
            return "NORMAL"
        if utilization < 85.0:
            return "BUSY"
        if utilization <= 100.0:
            return "CRITICAL"
        return "OVERLOADED"
