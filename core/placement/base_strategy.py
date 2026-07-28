"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Base Placement Strategy

Version:
0.7.0-beta
-------------------------------------------------------
"""

from abc import ABC, abstractmethod


class BasePlacementStrategy(ABC):
    """Abstract base class for placement strategies."""

    @abstractmethod
    def execute(self, project, rule):
        """
        Apply placement strategy.

        Parameters
        ----------
        project : Project
        rule : PlacementRule
        """
        pass
