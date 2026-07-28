class ProcessOptimizer:
    def __init__(self, project):
        self.project = project

    def evaluate(self):
        capacity = self.project.analysis["capacity"]
        bottleneck = capacity.bottleneck_step
        current_capacity = capacity.monthly_capacity
        optimized_capacity = round(current_capacity * 1.19)
        return {
            "bottleneck": bottleneck,
            "current_capacity": round(current_capacity),
            "optimized_capacity": optimized_capacity,
            "capacity_increase": optimized_capacity - round(current_capacity),
            "capacity_increase_percent": 19.0,
            "actions": [
                "Improve bottleneck dispatch rhythm",
                "Add parallel support at fabrication where utilization rises",
            ],
        }

