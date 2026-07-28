"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — Pydantic Schemas (Wire Format)

Description:
Pydantic v2 request/response models for the
/site-recommendation/analyze endpoint.  These mirror
the engine-layer dataclasses in site_model.py and form
the only bridge between the HTTP layer and the engine.

Version:
0.7.0-beta add-on
-------------------------------------------------------
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------

class MachineSpecSchema(BaseModel):
    """Wire representation of a single machine specification."""

    code: str = Field(..., description="Unique machine identifier, e.g. 'CNC-01'.")
    footprint_m: tuple[float, float] = Field(
        ..., description="(width, height) in metres."
    )
    power_kw: float = Field(..., ge=0.0, description="Electrical power demand in kW.")
    phase: int = Field(..., ge=1, le=3, description="Electrical supply phase (1 or 3).")
    label: str = Field(default="", description="Human-readable description of the machine.")
    assigned_area: str | None = Field(default=None, description="Shop / Phase area assigned to.")
    heat_output: str = Field(
        default="normal",
        description="Qualitative heat emission: 'normal', 'high', or 'critical'.",
    )
    vibration: str = Field(
        default="normal",
        description="Qualitative vibration level: 'normal' or 'high'.",
    )
    fire_class: str | None = Field(
        default=None,
        description="Fire hazard class (e.g. 'A', 'B', 'C'), or null.",
    )
    noise_db: float | None = Field(
        default=None,
        description="Peak operating noise in decibels (optional).",
    )
    clearance_service_m: float = Field(
        default=1.0,
        ge=0.0,
        description="Minimum service clearance around the machine in metres.",
    )
    category: str = Field(
        default="",
        description="Equipment category from xlsx import (e.g. 'CNC Machining'). Empty for manually-typed machines.",
    )


class SiteBoundarySchema(BaseModel):
    """Wire representation of the site boundary."""

    polygon: list[tuple[float, float]] = Field(
        ...,
        min_length=3,
        description=(
            "Ordered list of (x, y) vertices in metres forming a closed polygon. "
            "At least 3 vertices required."
        ),
    )
    setbacks_m: dict[str, float] = Field(
        default_factory=dict,
        description=(
            "Setback distances per cardinal direction in metres, "
            "e.g. {'north': 3.0, 'south': 3.0}."
        ),
    )
    utilities: dict[str, Any] = Field(
        default_factory=dict,
        description="Arbitrary utility metadata, e.g. {'power_phase': 3}.",
    )
    sub_boundaries: dict[str, list[tuple[float, float]]] = Field(
        default_factory=dict,
        description="Named shop sub-boundaries, e.g. {'Fabrication Shop': [[0,0], [20,0], [20,10], [0,10]]}.",
    )


class SiteInputRequest(BaseModel):
    """Top-level request body for POST /site-recommendation/analyze."""

    boundary: SiteBoundarySchema
    machines: list[MachineSpecSchema] = Field(
        ..., min_length=1, description="List of machines to place."
    )
    placement_mode: str = Field(
        default="optimized",
        description=(
            "Strategy for positioning: 'optimized' (SLP relationship-driven, default), "
            "'zones' (AI zone suggestion, legacy default before v4), "
            "or 'linear_production'. "
            "BREAKING CHANGE: default changed from 'zones' to 'optimized' in v4."
        )
    )


# ---------------------------------------------------------------------------
# Response models
# ---------------------------------------------------------------------------

class PlacedMachineSchema(BaseModel):
    """A machine assigned a physical position."""

    machine: MachineSpecSchema
    x: float = Field(..., description="Bottom-left X coordinate in metres.")
    y: float = Field(..., description="Bottom-left Y coordinate in metres.")
    rotation_deg: float = Field(default=0.0, description="Rotation in degrees.")


class ZoneSuggestionSchema(BaseModel):
    """A recommended placement zone."""

    zone_id: str
    label: str
    polygon: list[tuple[float, float]] = Field(
        ..., description="Zone boundary vertices in metres."
    )
    allowed_machine_codes: list[str] = Field(
        default_factory=list,
        description="Machine codes allowed in this zone. Empty means any machine.",
    )


class ConstraintViolationSchema(BaseModel):
    """A single constraint violation."""

    machine_code: str
    rule: str = Field(..., description="Rule identifier, e.g. 'NO_OVERLAP'.")
    description: str


class ConstraintReportSchema(BaseModel):
    """Aggregated constraint check result."""

    violations: list[ConstraintViolationSchema]
    passed: bool


class FactoryScoreSummarySchema(BaseModel):
    """Condensed scoring result."""

    factory_score: float = Field(..., ge=0.0, le=100.0)
    factory_readiness: str = Field(
        ...,
        description="Readiness tier: 'READY', 'GOOD', 'IMPROVEMENT REQUIRED', or 'NOT READY'.",
    )
    details: dict[str, Any] = Field(default_factory=dict)


class RelationshipEntrySchema(BaseModel):
    """A single SLP category-pair rating for the relationship chart."""

    category_a: str
    category_b: str
    rating: str = Field(..., description="SLP closeness rating: A/E/I/O/U/X.")
    reason: str
    source: str = Field(..., description="'ai' (AI-rated) or 'rule' (hard safety override).")


class SiteRecommendationResponse(BaseModel):
    """Complete response from POST /site-recommendation/analyze."""

    placements: list[PlacedMachineSchema]
    constraint_report: ConstraintReportSchema
    score_summary: FactoryScoreSummarySchema
    zones_used: list[ZoneSuggestionSchema]
    ai_provider_used: str = Field(
        ...,
        description="Provider that generated zones: 'groq', 'gemini', or 'fallback'.",
    )
    relationship_chart: list[RelationshipEntrySchema] | None = Field(
        default=None,
        description=(
            "SLP category-pair relationship ratings. Populated when placement_mode='optimized'. "
            "Null for 'zones' and 'linear_production' modes."
        ),
    )


# ---------------------------------------------------------------------------
# Import / Vision models
# ---------------------------------------------------------------------------

class ImportedMachineSchema(BaseModel):
    """A single machine spec extracted from a bulk register."""

    code: str
    footprint_m: tuple[float, float]
    power_kw: float
    phase: int
    label: str
    assigned_area: str | None
    fire_class: str | None
    clearance_service_m: float = 1.0
    category: str = ""


class ImportResultResponse(BaseModel):
    """Result of processing a bulk equipment register XLSX/CSV."""

    machines: list[ImportedMachineSchema]
    warnings: list[str]
    total_parsed: int
    total_expanded: int


class PDFExtractionResponse(BaseModel):
    """Result of extracting layout geometries from a drawing PDF."""

    boundary: SiteBoundarySchema | None = None
    confidence: float
    status: str
    raw_text: str

