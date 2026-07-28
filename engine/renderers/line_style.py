"""
=========================================================
CEP Line Style Library
Version : 0.5.0
Package : EP-10 Package-40
=========================================================

Centralized line styles for engineering drawings.

No renderer should hard-code:

- stroke width
- stroke colour
- dash patterns

Author : Crestview Engineering Platform
"""

from dataclasses import dataclass


# ---------------------------------------------------------
# Line Style
# ---------------------------------------------------------

@dataclass(frozen=True)
class LineStyle:
    """
    Standard engineering line style.
    """

    color: str
    width: float
    dasharray: str | None = None
    linecap: str = "round"
    linejoin: str = "round"


# =========================================================
# PLOT BOUNDARY
# =========================================================

PLOT = LineStyle(
    color="#000000",
    width=0.60
)


# =========================================================
# BUILDING OUTLINE
# =========================================================

BUILDING = LineStyle(
    color="#000000",
    width=0.35
)


# =========================================================
# MACHINE OUTLINE
# =========================================================

MACHINE = LineStyle(
    color="#222222",
    width=0.25
)


# =========================================================
# ROADS
# =========================================================

ROAD = LineStyle(
    color="#444444",
    width=0.30
)


# =========================================================
# PARKING
# =========================================================

PARKING = LineStyle(
    color="#666666",
    width=0.20
)


# =========================================================
# UTILITIES
# =========================================================

UTILITY = LineStyle(
    color="#008000",
    width=0.25,
    dasharray="6,3"
)


# =========================================================
# DIMENSIONS
# =========================================================

DIMENSION = LineStyle(
    color="#000000",
    width=0.18
)


# =========================================================
# CENTER LINE
# =========================================================

CENTER = LineStyle(
    color="#777777",
    width=0.13,
    dasharray="10,4,2,4"
)


# =========================================================
# HIDDEN LINE
# =========================================================

HIDDEN = LineStyle(
    color="#888888",
    width=0.13,
    dasharray="4,4"
)


# =========================================================
# GRID
# =========================================================

GRID = LineStyle(
    color="#CCCCCC",
    width=0.10,
    dasharray="2,2"
)
