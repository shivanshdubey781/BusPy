class CapacityOptimizer:
    def __init__(self, project):
        self.project = project

    def evaluate(self, target=70):
        capacity = self.project.analysis["capacity"]
        current = capacity.monthly_capacity
        return {
            "current_capacity": round(current),
            "target_capacity": target,
            "need_second_shift": current < target,
            "need_second_ced": current * 1.2 < target,
            "need_more_welders": current < target,
            "need_larger_store": False,
        }

