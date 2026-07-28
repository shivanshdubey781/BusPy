"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Placement Strategy Enum

Version:
0.7.0-beta

Description:
Defines all supported placement strategies.
-------------------------------------------------------
"""

from enum import Enum


class PlacementStrategy(Enum):
    """Supported machine placement strategies."""

    LINEAR = "LINEAR"
    GRID = "GRID"
    WALL = "WALL"
    CENTER = "CENTER"
