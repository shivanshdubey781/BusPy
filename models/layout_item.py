"""=========================================================
Module  : Layout Item
File    : layout_item.py
Version : 0.2.0
Status  : EP-01

Base class for every object that can be placed on a CEP layout.

All layout objects inherit the same positioning contract:
    page_x, page_y  — set by the Layout Engine (never from JSON)
    visible         — controls rendering

Future layout objects:
    Machine(LayoutItem)
    Road(LayoutItem)
    Parking(LayoutItem)
    Utility(LayoutItem)
    Robot(LayoutItem)
    Workstation(LayoutItem)
========================================================="""

from dataclasses import dataclass, field


@dataclass
class LayoutItem:
    """
    Base dataclass for any object positioned on the drawing canvas.

    Attributes:
        page_x  : Absolute position in effective metres (set by Layout Engine).
        page_y  : Absolute position in effective metres (set by Layout Engine).
        visible : When False the renderer skips this object entirely.

    Note:
        All three fields use init=False so they are invisible to JSON loaders
        and cannot be accidentally set via the constructor. They are written
        exclusively by the Layout Engine at runtime.
    """

    page_x:  float = field(default=0.0, init=False, repr=False)
    page_y:  float = field(default=0.0, init=False, repr=False)
    visible: bool  = field(default=True, init=False, repr=False)
