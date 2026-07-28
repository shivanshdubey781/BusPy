"""
=========================================================
CEP Dimension Style Library
Version : 0.5.0
Package : EP-10 Package-40
=========================================================

Centralized dimension drawing standards.

Every engineering dimension renderer
should use these definitions.

Author : Crestview Engineering Platform
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class DimensionStyle:
    """
    Standard engineering dimension style.
    """

    line_color: str = "#000000"

    line_width: float = 0.18

    extension_line_width: float = 0.18

    extension_offset: float = 2.0

    extension_overrun: float = 2.0

    arrow_length: float = 3.5

    arrow_width: float = 2.0

    text_gap: float = 2.5

    text_color: str = "#000000"

    text_size: int = 8

    font_family: str = "Arial"

    font_weight: str = "normal"


# ---------------------------------------------------------
# Default ISO Style
# ---------------------------------------------------------

ISO = DimensionStyle()


# ---------------------------------------------------------
# Bold Engineering Style
# ---------------------------------------------------------

ENGINEERING = DimensionStyle(

    line_width=0.25,

    extension_line_width=0.25,

    arrow_length=4.0,

    arrow_width=2.4,

    text_size=9,

    font_weight="bold"

)


# ---------------------------------------------------------
# Compact Layout Style
# ---------------------------------------------------------

COMPACT = DimensionStyle(

    line_width=0.15,

    extension_line_width=0.15,

    arrow_length=3.0,

    arrow_width=1.8,

    text_size=7

)
