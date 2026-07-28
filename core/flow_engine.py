"""
-------------------------------------------------------
Factory Flow Engine
-------------------------------------------------------
"""


from core.base_engine import BaseEngine

class FlowEngine(BaseEngine):
    name = "Factory Flow"

    def __init__(self, project, flow_steps):

        self.project = project
        self.flow_steps = sorted(
            flow_steps,
            key=lambda x: x.sequence
        )

    def execute(self):

        print()
        print("Factory Flow Engine")
        print()

        print(f"Loaded Steps : {len(self.flow_steps)}")
        print()

        expected = 1

        for step in self.flow_steps:

            if step.sequence != expected:

                raise ValueError(
                    f"Flow sequence error : "
                    f"Expected {expected}, "
                    f"Found {step.sequence}"
                )

            print(
                f"{step.sequence:>2}  "
                f"{step.name:<18}"
                f"{step.from_department}"
                f" -> "
                f"{step.to_department}"
            )

            expected += 1

        self.project.flow_steps = self.flow_steps

        department_building = {
            "STORE": "B005",
            "FAB":   "B002",
            "ASM":   "B003",
            "CED":   "B004",
            "QA":    "B004",
            "DISP":  "B003",
        }

        building_lookup = {
            b.building_id: b
            for b in self.project.buildings
        }

        for step in self.flow_steps:

            step.from_building = building_lookup.get(
                department_building.get(step.from_department)
            )

            step.to_building = building_lookup.get(
                department_building.get(step.to_department)
            )

        print()
        print("Flow Graph Created.")
