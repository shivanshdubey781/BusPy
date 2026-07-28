"""=========================================================
Module  : Utility Model
File    : utility.py
Version : 0.0.24
========================================================="""

from pydantic import BaseModel


class Utility(BaseModel):
    utility_id: str
    code: str
    name: str
    category: str
    capacity: str
    offset_x: float
    offset_y: float
    length: float
    width: float
