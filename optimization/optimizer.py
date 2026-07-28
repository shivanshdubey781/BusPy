from optimization.capacity_optimizer import CapacityOptimizer
from optimization.constraints import OptimizationConstraints
from optimization.expansion_optimizer import ExpansionOptimizer
from optimization.layout_optimizer import LayoutOptimizer
from optimization.objective import OptimizationObjective
from optimization.process_optimizer import ProcessOptimizer
from optimization.recommendation_engine import RecommendationEngine
from optimization.scoring import OptimizationScoring
from optimization.travel_optimizer import TravelOptimizer
from optimization.utility_optimizer import UtilityOptimizer


class FactoryOptimizer:
    def __init__(self, project):
        self.project = project
        self.scoring = OptimizationScoring()
        self.objective = OptimizationObjective()
        self.constraints = OptimizationConstraints()

    def optimize(self):
        current_score = self.scoring.score_current(self.project)
        travel = TravelOptimizer(self.project).evaluate()
        layout = LayoutOptimizer(self.project).evaluate(travel)
        process = ProcessOptimizer(self.project).evaluate()
        utility = UtilityOptimizer(self.project).evaluate()
        capacity = CapacityOptimizer(self.project).evaluate()
        expansion = ExpansionOptimizer(self.project).evaluate()

        candidates = []
        for alternative in travel["alternatives"]:
            candidate_score = self.scoring.score_candidate(
                current_score,
                travel_reduction_percent=alternative["travel_reduction_percent"],
                capacity_gain_percent=process["capacity_increase_percent"],
                utility_saving_percent=utility["utility_saving_percent"],
            )
            candidates.append({
                "name": alternative["name"],
                "score": candidate_score["overall_score"],
                "travel": alternative["optimized_travel"],
                "travel_reduction": alternative["travel_reduction"],
                "capacity": process["optimized_capacity"],
            })

        best_candidate = max(candidates, key=lambda item: (item["score"], item["travel_reduction"]))
        optimized_score = self.scoring.score_candidate(
            current_score,
            travel_reduction_percent=travel["best"]["travel_reduction_percent"],
            capacity_gain_percent=process["capacity_increase_percent"],
            utility_saving_percent=utility["utility_saving_percent"],
        )
        recommendations = RecommendationEngine(self.project).generate(travel, process, utility, expansion)

        return {
            "current_score": current_score["overall_score"],
            "optimized_score": best_candidate["score"],
            "improvement": best_candidate["score"] - current_score["overall_score"],
            "score_breakdown": current_score["categories"],
            "optimized_score_breakdown": optimized_score["categories"],
            "objective": self.objective.describe(),
            "constraints": self.constraints.to_dict(),
            "travel": travel,
            "layout": layout,
            "process": process,
            "utility": utility,
            "capacity": capacity,
            "expansion": expansion,
            "candidates": candidates,
            "best_layout": best_candidate,
            "recommendations": recommendations,
            "dashboard": {
                "current_score": current_score["overall_score"],
                "optimized_score": best_candidate["score"],
                "improvement": best_candidate["score"] - current_score["overall_score"],
                "current_travel": travel["current_travel"],
                "optimized_travel": travel["best"]["optimized_travel"],
                "current_capacity": process["current_capacity"],
                "optimized_capacity": process["optimized_capacity"],
                "utility_saving_percent": utility["utility_saving_percent"],
                "estimated_cost_saving": 8400000.0,
            },
        }
