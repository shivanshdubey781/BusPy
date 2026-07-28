"""
-------------------------------------------------------
Factory Optimization Engine
-------------------------------------------------------
"""

from core.base_engine import BaseEngine
from optimization.optimizer import FactoryOptimizer


class OptimizationEngine(BaseEngine):
    name = "Optimization"

    def __init__(self, project):
        self.project = project

    def execute(self):
        print()
        print("Optimization Engine")
        print()

        optimizer = FactoryOptimizer(self.project)
        result = optimizer.optimize()

        self.project.analysis["optimization"] = result
        self.project.optimization = result

        self.print_result(result)
        return result

    def print_result(self, result):
        print(f"Current Score      : {result['current_score']} / 100")
        print()
        print("Factory Score")
        for label, value in result["score_breakdown"].items():
            print(f"    {self.title(label):<18}: {value}")
        print()
        print("Searching alternatives...")
        print()

        for candidate in result["candidates"]:
            print(candidate["name"])
            print(f"    Score    : {candidate['score']}")
            print(f"    Travel   : {candidate['travel']:.1f} m")
            print(f"    Capacity : {candidate['capacity']:.0f} buses/month")
            print()

        dashboard = result["dashboard"]
        print("Best Layout")
        print(result["best_layout"]["name"])
        print()
        print(f"Optimized Score    : {dashboard['optimized_score']} / 100")
        print(f"Improvement         : +{dashboard['improvement']}")
        print(f"Travel Reduction    : {result['travel']['best']['travel_reduction']:.1f} m")
        print(f"Travel Reduction %  : {result['travel']['best']['travel_reduction_percent']:.1f}%")
        print(f"Capacity            : +{result['process']['capacity_increase']:.0f} buses")
        print(f"Utility Saving      : {result['utility']['utility_saving_percent']:.1f}%")
        print(f"Recommendations     : {len(result['recommendations'])}")
        print()
        print("Optimization Complete.")

    def title(self, value):
        return str(value).replace("_", " ").title()
