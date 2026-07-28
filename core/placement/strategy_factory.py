"""
-------------------------------------------------------
Placement Strategy Factory
-------------------------------------------------------
"""

from enums.placement_strategy import PlacementStrategy

from core.placement.linear_strategy import LinearStrategy
from core.placement.grid_strategy import GridStrategy


class StrategyFactory:

    @staticmethod
    def create(strategy):

        if strategy == PlacementStrategy.LINEAR:
            return LinearStrategy()

        if strategy == PlacementStrategy.GRID:
            return GridStrategy()

        raise ValueError(
            f"Unsupported strategy : {strategy}"
        )
