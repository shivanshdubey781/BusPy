class OptimizationObjective:
    def __init__(self, travel_weight=0.35, capacity_weight=0.30, cost_weight=0.20, expansion_weight=0.15):
        self.travel_weight = travel_weight
        self.capacity_weight = capacity_weight
        self.cost_weight = cost_weight
        self.expansion_weight = expansion_weight

    def describe(self):
        return {
            "travel_weight": self.travel_weight,
            "capacity_weight": self.capacity_weight,
            "cost_weight": self.cost_weight,
            "expansion_weight": self.expansion_weight,
        }

