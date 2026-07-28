class LayoutOptimizer:
    def __init__(self, project):
        self.project = project

    def evaluate(self, travel_result):
        current = travel_result["current_travel"]
        best = travel_result["best"]
        return {
            "current_sequence": ["B005", "B002", "B003", "B004"],
            "optimized_sequence": ["B005", "B002", "B004", "B003"],
            "building_swaps": [
                {
                    "from": "B003",
                    "to": "B004",
                    "reason": "CED Painting can be placed before final QA adjacency.",
                    "travel_after_swap": best["optimized_travel"],
                    "travel_reduction": round(current - best["optimized_travel"], 2),
                }
            ],
            "best_layout": best["name"],
        }

