"""
=========================================================
CEP Text Style Library
Version : 0.5.0
Package : EP-10 Package-40
=========================================================

Centralized text styles for all engineering drawings.

No renderer should hard-code font size,
font family or text colour.

Author : Crestview Engineering Platform
"""

from dataclasses import dataclass


# ---------------------------------------------------------
# Text Style
# ---------------------------------------------------------

@dataclass(frozen=True)
class TextStyle:

    font_family: str

    font_size: int

    font_weight: str = "normal"

    fill: str = "#000000"

    anchor: str = "middle"


# =========================================================
# BUILDING ID
# =========================================================

BUILDING_ID = TextStyle(

    font_family="Arial",

    font_size=14,

    font_weight="600"
)


# =========================================================
# BUILDING NAME
# =========================================================

BUILDING_NAME = TextStyle(

    font_family="Arial",

    font_size=10
)


# =========================================================
# BUILDING SIZE
# =========================================================

BUILDING_SIZE = TextStyle(

    font_family="Arial",

    font_size=9,

    fill="#444444"
)


# =========================================================
# MACHINE LABEL
# =========================================================

MACHINE = TextStyle(

    font_family="Arial",

    font_size=8,

    font_weight="bold"
)


# =========================================================
# DIMENSIONS
# =========================================================

DIMENSION = TextStyle(

    font_family="Arial",

    font_size=8
)


# =========================================================
# LEGEND
# =========================================================

LEGEND_TITLE = TextStyle(

    font_family="Arial",

    font_size=13,

    font_weight="bold"
)

LEGEND_ITEM = TextStyle(

    font_family="Arial",

    font_size=8
)


# =========================================================
# TITLE BLOCK
# =========================================================

DRAWING_TITLE = TextStyle(

    font_family="Arial",

    font_size=15,

    font_weight="bold"
)

TITLE_LABEL = TextStyle(

    font_family="Arial",

    font_size=8,

    font_weight="bold",

    anchor="start"
)

TITLE_VALUE = TextStyle(

    font_family="Arial",

    font_size=8,

    anchor="start"
)


# =========================================================
# NORTH ARROW
# =========================================================

NORTH = TextStyle(

    font_family="Arial",

    font_size=18,

    font_weight="bold"
)
