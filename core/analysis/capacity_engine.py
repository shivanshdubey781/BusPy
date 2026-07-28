"""
-------------------------------------------------------
Capacity Engine
-------------------------------------------------------
"""

import time
from core.base_engine import BaseEngine
from models.analysis.step_capacity import StepCapacity


class CapacityEngine(BaseEngine):
    name = "Capacity"

    # Working hours configuration
    HOURS_PER_SHIFT = 8.0
    SHIFTS_PER_DAY = 1.0
    DAYS_PER_MONTH = 26.0

    # Default cycle times (min/bus) by machine group
    DEFAULT_CYCLE_TIMES = {
        "STORE":        30.0,
        "CNC":          45.0,
        "PRESS_BRAKE":  60.0,
        "MIG_WELDING":  90.0,
        "ASSEMBLY":     120.0,
        "CED":          180.0,
        "QA":           60.0,
    }

    def __init__(self, project, process_steps):
        self.project = project
        self.process_steps = process_steps

    def execute(self):
        start_time = time.time()

        print()
        print("Capacity Engine")
        print()

        working_minutes = (
            self.HOURS_PER_SHIFT
            * self.SHIFTS_PER_DAY
            * 60.0
        )

        min_monthly = float("inf")
        bottleneck_step = ""
        bottleneck_machine = ""

        for step in self.process_steps:

            cycle_time = step.cycle_time
            if cycle_time == 0.0:
                cycle_time = self.DEFAULT_CYCLE_TIMES.get(
                    step.machine_group, 60.0
                )

            if cycle_time > 0:
                hourly = 60.0 / cycle_time
                daily = working_minutes / cycle_time
                monthly = daily * self.DAYS_PER_MONTH
            else:
                hourly = 0.0
                daily = 0.0
                monthly = 0.0

            sc = StepCapacity(
                step_number=step.sequence,
                step_name=step.name,
                machine=step.machine_group,
                cycle_time=cycle_time,
                hourly_capacity=round(hourly, 1),
                daily_capacity=round(daily, 1),
                monthly_capacity=round(monthly, 1),
            )

            self.project.analysis.capacity.step_capacities.append(sc)

            print(f"{step.name}")
            print(f"    Hourly Capacity  : {sc.hourly_capacity:.2f} buses/hr")
            print(f"    Daily Capacity   : {sc.daily_capacity:.1f} buses/day")
            print(f"    Monthly Capacity : {sc.monthly_capacity:.0f} buses/month")
            print(f"    Cycle Time       : {cycle_time:.0f} min")
            print()

            if monthly < min_monthly:
                min_monthly = monthly
                bottleneck_step = step.name
                bottleneck_machine = step.machine_group

        self.project.analysis.capacity.hourly_capacity = round(
            60.0 / max(sc.cycle_time for sc in self.project.analysis.capacity.step_capacities), 1
        ) if self.project.analysis.capacity.step_capacities else 0.0

        self.project.analysis.capacity.daily_capacity = round(
            working_minutes / max(sc.cycle_time for sc in self.project.analysis.capacity.step_capacities), 1
        ) if self.project.analysis.capacity.step_capacities else 0.0

        self.project.analysis.capacity.monthly_capacity = round(min_monthly, 1)
        self.project.analysis.capacity.bottleneck_step = bottleneck_step
        self.project.analysis.capacity.bottleneck_machine = bottleneck_machine
        self.project.analysis.capacity.calculated = True
        self.project.analysis.capacity.calculation_time = time.time() - start_time

        print()
        print("-----------------------------")
        print(f"Factory Capacity  : {min_monthly:.0f} buses/month")
        print(f"Bottleneck        : {bottleneck_step} ({bottleneck_machine})")
        print()
        return self.project.analysis.capacity
