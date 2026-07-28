"""
-------------------------------------------------------
Placement Engine
-------------------------------------------------------
"""

from core.placement.strategy_factory import StrategyFactory


from core.base_engine import BaseEngine

class PlacementEngine(BaseEngine):
    name = "Placement"

    def __init__(self, project, rules):

        self.project = project
        self.rules = rules

    def execute(self):

        print()
        print("Placement Engine")

        for rule in self.rules:

            strategy = StrategyFactory.create(
                rule.strategy
            )

            strategy.execute(
                self.project,
                rule
            )

        print()
        print("Placement Complete.")
