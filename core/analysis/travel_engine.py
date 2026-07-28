import time
from core.base_engine import BaseEngine
from models.analysis.step_travel import StepTravel

class TravelEngine(BaseEngine):
    name = "Travel"
    
    WALKING_SPEED = 75.0      # m/min
    FORKLIFT_SPEED = 120.0    # m/min
    AGV_SPEED = 90.0          # m/min

    def __init__(self, project):
        self.project = project

    def execute(self):
        start_time = time.time()
        print()
        print("Travel Engine")
        print()

        total_time = 0.0

        if not self.project.analysis.distance.calculated:
            print("Distance Engine must run before Travel Engine.")
            return

        for sd in self.project.analysis.distance.step_distances:
            
            # Default to Forklift for now
            transport_mode = "Forklift"
            speed = self.FORKLIFT_SPEED
            
            if sd.distance == 0:
                travel_time = 0.0
            else:
                travel_time = sd.distance / speed
                
            st = StepTravel(
                step_number=sd.step_number,
                step_name=sd.step_name,
                transport_mode=transport_mode,
                distance=sd.distance,
                speed=speed,
                travel_time=travel_time
            )
            
            self.project.analysis.travel.step_travels.append(st)
            total_time += travel_time
            
            print(f"{sd.step_name}")
            print(f"    Distance : {sd.distance:.2f} m")
            print(f"    Time     : {travel_time:.2f} min\n")

        self.project.analysis.travel.total_travel_time = total_time
        self.project.analysis.travel.calculated = True
        self.project.analysis.travel.calculation_time = time.time() - start_time
        
        print("-----------------------------")
        print(f"Total Travel Time : {total_time:.2f} min")
        print()
        return self.project.analysis.travel
