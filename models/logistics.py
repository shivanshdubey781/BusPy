"""=========================================================
Module  : Logistics Model
File    : logistics.py
Version : 0.0.14
========================================================="""

from pydantic import BaseModel


class Logistics(BaseModel):
    logistics_id: str
    flow: str
    source: str
    destination: str
