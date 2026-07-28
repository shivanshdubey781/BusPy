"""
=========================================================
CEP Flow Style Library
Version : 0.4.0
Package : EP-09 Package-39
=========================================================

Central style definitions for all engineering flows.

Renderers should NEVER hard-code colours,
line widths or dash styles.

Author : Crestview Engineering Platform
"""

from dataclasses import dataclass


# ---------------------------------------------------------
# Flow Style
# ---------------------------------------------------------

@dataclass(frozen=True)
class FlowStyle:
    """
    Standard drawing style for engineering flows.
    """

    color: str
    width: float
    dasharray: str | None = None
    opacity: float = 1.0


# =========================================================
# MATERIAL FLOW
# =========================================================

MATERIAL = FlowStyle(
    color="#0066CC",
    width=1.8
)


# =========================================================
# UTILITIES
# =========================================================

UTILITY = FlowStyle(
    color="#008000",
    width=1.5,
    dasharray="8,4"
)


# =========================================================
# COMPRESSED AIR
# =========================================================

AIR = FlowStyle(
    color="#00AAAA",
    width=1.5,
    dasharray="6,3"
)


# =========================================================
# ELECTRICAL
# =========================================================

ELECTRICAL = FlowStyle(
    color="#CC0000",
    width=1.5,
    dasharray="4,2"
)


# =========================================================
# FIRE WATER
# =========================================================

FIRE = FlowStyle(
    color="#FF0099",
    width=1.5,
    dasharray="10,4"
)


# =========================================================
# FORKLIFT MOVEMENT
# =========================================================

FORKLIFT = FlowStyle(
    color="#FF8800",
    width=2.0,
    dasharray="12,6"
)


# =========================================================
# AGV ROUTE
# =========================================================

AGV = FlowStyle(
    color="#6633CC",
    width=1.8,
    dasharray="5,5"
)


# =========================================================
# CONVEYOR
# =========================================================

CONVEYOR = FlowStyle(
    color="#555555",
    width=2.2
)


# =========================================================
# FUTURE EXPANSION
# =========================================================

FUTURE = FlowStyle(
    color="#999999",
    width=1.2,
    dasharray="3,3",
    opacity=0.65
)
