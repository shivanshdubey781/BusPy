class ExpansionOptimizer:
    def __init__(self, project):
        self.project = project

    def evaluate(self, target=70):
        capacity = self.project.analysis["capacity"].monthly_capacity
        gap = max(0.0, target - capacity)
        return {
            "target": target,
            "capacity_gap": round(gap),
            "second_shift_required": gap > 0,
            "new_ced_required": gap > capacity * 0.2,
            "store_expansion_required": False,
            "recommended_phase": "Phase-1 shift and manpower optimization" if gap else "No immediate expansion",
        }

