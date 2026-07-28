"""
-------------------------------------------------------
Distance Engine
-------------------------------------------------------
"""

import math
import time
from models.analysis.step_distance import StepDistance

from core.base_engine import BaseEngine

class DistanceEngine(BaseEngine):
    name = "Distance"

    def __init__(self, project):

        self.project = project

    def execute(self):
        start_time = time.time()

        print()
        print("Distance Engine")
        print()

        total = 0.0

        if not hasattr(self.project, "flow_steps"):
            return

        for step in self.project.flow_steps:

            if not step.from_building:
                continue

            if not step.to_building:
                continue

            b1 = step.from_building
            b2 = step.to_building

            x1 = b1.page_x + b1.length_m / 2
            y1 = b1.page_y + b1.width_m / 2

            x2 = b2.page_x + b2.length_m / 2
            y2 = b2.page_y + b2.width_m / 2

            dx = x2 - x1
            dy = y2 - y1

            distance = math.sqrt(dx * dx + dy * dy)

            step.distance = distance

            total += distance
            
            sd = StepDistance(
                step_number=step.sequence,
                step_name=step.name,
                source_department=step.from_department,
                destination_department=step.to_department,
                source_building=b1.building_id,
                destination_building=b2.building_id,
                distance=distance
            )
            
            self.project.analysis.distance.step_distances.append(sd)

            print(
                f"{step.name:<20}"
                f"{distance:8.2f} m"
            )

        print()

        print("-------------------------------")
        print(
            f"Total Material Travel : "
            f"{total:.2f} m"
        )

        self.project.analysis.distance.total_material_travel = total
        self.project.analysis.distance.calculated = True
        self.project.analysis.distance.calculation_time = time.time() - start_time
        return self.project.analysis.distance
