"""
-------------------------------------------------------
Grid Placement Strategy
-------------------------------------------------------
"""

from core.placement.base_strategy import BasePlacementStrategy


class GridStrategy(BasePlacementStrategy):

    def execute(self, project, rule):

        machines = [
            m for m in project.machines
            if m.machine_type == rule.machine_group
        ]

        print(f"\nStrategy : {rule.strategy.value}")

        index = 0

        for row in range(rule.rows):

            for col in range(rule.columns):

                if index >= len(machines):
                    return

                machine = machines[index]

                x = rule.start_x + col * rule.spacing_x
                y = rule.start_y + row * rule.spacing_y

                machine.offset_x = x
                machine.offset_y = y

                print(
                    f"  {machine.code} -> ({x:.1f}, {y:.1f})"
                )

                index += 1
