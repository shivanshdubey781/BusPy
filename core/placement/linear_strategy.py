"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Linear Placement Strategy
-------------------------------------------------------
"""

from core.placement.base_strategy import BasePlacementStrategy


class LinearStrategy(BasePlacementStrategy):
    """Places machines in a straight line."""

    def execute(self, project, rule):

        machines = [
            m for m in project.machines
            if m.machine_type == rule.machine_group
        ]

        x = rule.start_x
        y = rule.start_y

        print(f"\nStrategy : {rule.strategy.value}")

        for machine in machines:

            machine.offset_x = x
            machine.offset_y = y

            print(
                f"  {machine.code} -> ({x:.1f}, {y:.1f})"
            )

            x += rule.spacing_x
            y += rule.spacing_y
