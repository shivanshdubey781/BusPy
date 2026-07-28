"""=========================================================
Module  : Department Model
File    : department.py
Version : 0.0.8
========================================================="""

from pydantic import BaseModel


class Department(BaseModel):
    department_id: str
    name: str
    code: str
    head: str
