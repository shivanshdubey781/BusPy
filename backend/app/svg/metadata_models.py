from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


ObjectType = Literal["building", "department", "equipment"]


class SvgMetadataObject(BaseModel):
    svg_id: str
    guid: str
    type: ObjectType
    code: str
    name: str
    building: str | None = None
    department: str | None = None
    status: str = "ACTIVE"
    x: float | None = None
    y: float | None = None
    width: float | None = None
    height: float | None = None


class SvgMetadataDocument(BaseModel):
    version: str = "1.0"
    layout: str = "GA001"
    generated_at: datetime
    objects: list[SvgMetadataObject] = Field(default_factory=list)


class SvgValidationReport(BaseModel):
    version: str = "1.0"
    layout: str = "GA001"
    generated_at: datetime
    mapped_objects: list[str] = Field(default_factory=list)
    missing_objects: list[str] = Field(default_factory=list)
    duplicate_guids: list[str] = Field(default_factory=list)
    duplicate_svg_ids: list[str] = Field(default_factory=list)
    unused_svg_objects: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
