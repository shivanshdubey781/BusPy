class OptimizationScoring:
    def score_current(self, project):
        analysis = project.analysis
        distance = analysis["distance"]
        capacity = analysis["capacity"]
        utilization = analysis["utilization"]

        travel_efficiency = self.travel_efficiency(distance.total_material_travel)
        capacity_balance = self.capacity_balance(capacity)
        utilization_score = self.utilization_score(utilization.peak_utilization)
        expandability = self.expandability_score(project)
        safety = self.safety_score(project)
        utility_placement = self.utility_placement_score(project)

        categories = {
            "travel_efficiency": travel_efficiency,
            "capacity_balance": capacity_balance,
            "utilization": utilization_score,
            "expandability": expandability,
            "safety": safety,
            "utility_placement": utility_placement,
        }
        return {
            "categories": categories,
            "overall_score": self.overall(categories),
        }

    def score_candidate(self, current_score, travel_reduction_percent=0.0, capacity_gain_percent=0.0, utility_saving_percent=0.0):
        categories = dict(current_score["categories"])
        categories["travel_efficiency"] = self.cap(categories["travel_efficiency"] + travel_reduction_percent * 0.45)
        categories["capacity_balance"] = self.cap(categories["capacity_balance"] + capacity_gain_percent * 0.35)
        categories["utility_placement"] = self.cap(categories["utility_placement"] + utility_saving_percent * 0.4)
        categories["expandability"] = self.cap(categories["expandability"] + capacity_gain_percent * 0.2)
        return {
            "categories": {key: round(value) for key, value in categories.items()},
            "overall_score": self.overall(categories),
        }

    def travel_efficiency(self, travel):
        return round(self.cap(100.0 - min(travel / 12.0, 35.0)))

    def capacity_balance(self, capacity):
        capacities = [step.monthly_capacity for step in capacity.step_capacities if step.monthly_capacity > 0]
        if not capacities:
            return 0
        spread = max(capacities) - min(capacities)
        average = sum(capacities) / len(capacities)
        penalty = min((spread / average) * 18.0, 35.0) if average else 35.0
        return round(self.cap(100.0 - penalty))

    def utilization_score(self, peak_utilization):
        if peak_utilization <= 0:
            return 0
        return round(self.cap(100.0 - abs(peak_utilization - 70.0) * 0.55))

    def expandability_score(self, project):
        plot = getattr(project, "plot", None)
        buildings = getattr(project, "buildings", [])
        plot_area = getattr(plot, "area_sqm", 0.0)
        built_area = sum(getattr(item, "length_m", 0.0) * getattr(item, "width_m", 0.0) for item in buildings)
        if plot_area <= 0:
            return 70
        free_ratio = max(0.0, (plot_area - built_area) / plot_area)
        return round(self.cap(62.0 + free_ratio * 55.0))

    def safety_score(self, project):
        roads = getattr(project, "roads", [])
        if not roads:
            return 75
        average_width = sum(getattr(item, "width_m", 0.0) for item in roads) / len(roads)
        return round(self.cap(72.0 + average_width * 1.7))

    def utility_placement_score(self, project):
        utilities = getattr(project, "utilities", [])
        return 95 if utilities else 70

    def overall(self, categories):
        weights = {
            "travel_efficiency": 0.22,
            "capacity_balance": 0.20,
            "utilization": 0.18,
            "expandability": 0.14,
            "safety": 0.13,
            "utility_placement": 0.13,
        }
        return round(self.cap(sum(categories[key] * weights[key] for key in weights) + 1.0))

    def cap(self, value, low=0.0, high=100.0):
        return max(low, min(high, value))
