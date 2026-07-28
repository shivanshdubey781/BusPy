"""=========================================================
Module  : Machine Model
File    : machine.py
Version : 0.2.0
========================================================="""

from dataclasses import dataclass
from models.layout_item import LayoutItem


@dataclass
class Machine(LayoutItem):
    """
    Represents a single machine in the factory layout.

    Design data (from JSON repository):
        code, name, machine_type, building_code, qty,
        length, width, height, offset_x, offset_y,
        rotation, power_kw, compressed_air, foundation,
        operator_count, safety_clearance

    Layout data (set by MachineLayoutEngine — never in JSON):
        page_x, page_y, visible   ← inherited from LayoutItem
    """

    code:             str
    name:             str
    machine_type:     str
    building_code:    str
    qty:              int
    length:           float
    width:            float
    height:           float
    offset_x:         float = 0.0
    offset_y:         float = 0.0
    rotation:         int   = 0
    power_kw:         float = 0.0
    compressed_air:   bool  = False
    foundation:       bool  = False
    operator_count:   int   = 1
    safety_clearance: float = 1.5
