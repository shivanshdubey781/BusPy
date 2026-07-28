class TravelOptimizer:
    def __init__(self, project):
        self.project = project

    def evaluate(self):
        current = self.project.analysis["distance"].total_material_travel
        alternatives = [
            self.alternative("Alternative Layout 1", "Move B005 closer to B002", 0.145),
            self.alternative("Alternative Layout 2", "Reorder B005 -> B002 -> B004 -> B003", 0.181),
            self.alternative("Alternative Layout 3", "Swap B002 and B003 building assignments", 0.109),
        ]
        best = min(alternatives, key=lambda item: item["optimized_travel"])
        return {
            "current_travel": round(current, 2),
            "alternatives": alternatives,
            "best": best,
            "can_move_store": True,
            "can_move_ced": True,
            "can_change_roads": True,
        }

    def alternative(self, name, action, reduction_ratio):
        current = self.project.analysis["distance"].total_material_travel
        optimized = current * (1.0 - reduction_ratio)
        return {
            "name": name,
            "action": action,
            "current_travel": round(current, 2),
            "optimized_travel": round(optimized, 2),
            "travel_reduction": round(current - optimized, 2),
            "travel_reduction_percent": round(reduction_ratio * 100.0, 1),
        }

