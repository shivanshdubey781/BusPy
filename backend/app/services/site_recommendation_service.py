"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — Service Layer

Description:
Converts Pydantic schemas to engine dataclasses,
builds the recommendation engine, runs the pipeline,
and converts results back to Pydantic schemas.
Handles bulk Excel/CSV file imports and PDF layout vision extractions.

Version:
0.7.0-beta add-on v2
-------------------------------------------------------
"""

from __future__ import annotations

import base64
import io
import logging
import os
import shutil
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from fastapi import UploadFile

from app.schemas.site_recommendation import (
    ConstraintReportSchema,
    ConstraintViolationSchema,
    FactoryScoreSummarySchema,
    ImportedMachineSchema,
    ImportResultResponse,
    MachineSpecSchema,
    PDFExtractionResponse,
    PlacedMachineSchema,
    RelationshipEntrySchema,
    SiteBoundarySchema,
    SiteInputRequest,
    SiteRecommendationResponse,
    ZoneSuggestionSchema,
)
from engine.site_recommendation import equipment_importer
from engine.site_recommendation import pdf_site_reader
from engine.site_recommendation.ai_zone_advisor import AIZoneAdvisor
from engine.site_recommendation.config import get_ai_provider_config
from engine.site_recommendation.constraint_aware_strategy import (
    ConstraintAwareStrategy,
)
from engine.site_recommendation.site_model import (
    MachineSpec,
    PlacedMachine,
    PlacementResult,
    SiteBoundary,
    SiteInputSet,
    SiteRecommendationResult,
    ZoneSuggestion,
)
from engine.site_recommendation.site_recommendation_engine import (
    SiteRecommendationEngine,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Schema → dataclass converters
# ---------------------------------------------------------------------------

def _boundary_from_schema(schema: SiteBoundarySchema) -> SiteBoundary:
    sub_bounds: dict[str, tuple[tuple[float, float], ...]] = {}
    if schema.sub_boundaries:
        for name, poly in schema.sub_boundaries.items():
            sub_bounds[name] = tuple((float(x), float(y)) for x, y in poly)
            
    return SiteBoundary(
        polygon=tuple((float(x), float(y)) for x, y in schema.polygon),
        setbacks_m=dict(schema.setbacks_m),
        utilities=dict(schema.utilities),
        sub_boundaries=sub_bounds,
    )


def _machine_from_schema(schema: MachineSpecSchema) -> MachineSpec:
    return MachineSpec(
        code=schema.code,
        footprint_m=(float(schema.footprint_m[0]), float(schema.footprint_m[1])),
        power_kw=float(schema.power_kw),
        phase=int(schema.phase),
        label=schema.label,
        assigned_area=schema.assigned_area,
        heat_output=schema.heat_output,
        vibration=schema.vibration,
        fire_class=schema.fire_class,
        noise_db=float(schema.noise_db) if schema.noise_db is not None else None,
        clearance_service_m=float(schema.clearance_service_m),
        category=schema.category,
    )


def _site_input_from_request(request: SiteInputRequest) -> SiteInputSet:
    return SiteInputSet(
        boundary=_boundary_from_schema(request.boundary),
        machines=tuple(_machine_from_schema(m) for m in request.machines),
    )


# ---------------------------------------------------------------------------
# Dataclass → schema converters
# ---------------------------------------------------------------------------

def _placed_machine_to_schema(pm: PlacedMachine) -> PlacedMachineSchema:
    m = pm.machine
    return PlacedMachineSchema(
        machine=MachineSpecSchema(
            code=m.code,
            footprint_m=(m.footprint_m[0], m.footprint_m[1]),
            power_kw=m.power_kw,
            phase=m.phase,
            label=m.label,
            assigned_area=m.assigned_area,
            heat_output=m.heat_output,
            vibration=m.vibration,
            fire_class=m.fire_class,
            noise_db=m.noise_db,
            clearance_service_m=m.clearance_service_m,
            category=m.category,
        ),
        x=pm.x,
        y=pm.y,
        rotation_deg=pm.rotation_deg,
    )


def _zone_to_schema(z: ZoneSuggestion) -> ZoneSuggestionSchema:
    return ZoneSuggestionSchema(
        zone_id=z.zone_id,
        label=z.label,
        polygon=[(x, y) for x, y in z.polygon],
        allowed_machine_codes=list(z.allowed_machine_codes),
    )


def _result_to_response(result: SiteRecommendationResult) -> SiteRecommendationResponse:
    placements = [
        _placed_machine_to_schema(pm)
        for pm in result.placement_result.placements
    ]
    violations = [
        ConstraintViolationSchema(
            machine_code=v.machine_code,
            rule=v.rule,
            description=v.description,
        )
        for v in result.constraint_report.violations
    ]
    constraint_report = ConstraintReportSchema(
        violations=violations,
        passed=result.constraint_report.passed,
    )
    score_summary = FactoryScoreSummarySchema(
        factory_score=result.score_summary.factory_score,
        factory_readiness=result.score_summary.factory_readiness,
        details=dict(result.score_summary.details),
    )
    zones_used = [_zone_to_schema(z) for z in result.zones_used]

    # Serialize SLP relationship chart (optimized mode only, None otherwise)
    relationship_chart_schemas: list[RelationshipEntrySchema] | None = None
    if result.relationship_chart is not None:
        rc = result.relationship_chart
        relationship_chart_schemas = [
            RelationshipEntrySchema(
                category_a=e.category_a,
                category_b=e.category_b,
                rating=e.rating.value,
                reason=e.reason,
                source=e.source,
            )
            for e in rc.all_entries()
        ]

    return SiteRecommendationResponse(
        placements=placements,
        constraint_report=constraint_report,
        score_summary=score_summary,
        zones_used=zones_used,
        ai_provider_used=result.ai_provider_used,
        relationship_chart=relationship_chart_schemas,
    )


# ---------------------------------------------------------------------------
# Public service functions
# ---------------------------------------------------------------------------

def run_recommendation(payload: SiteInputRequest) -> SiteRecommendationResponse:
    """Convert a request payload into a site recommendation response."""
    try:
        config = get_ai_provider_config()
        site = _site_input_from_request(payload)
        advisor = AIZoneAdvisor(provider=config.provider, config=config)  # type: ignore[arg-type]
        strategy = ConstraintAwareStrategy()
        engine = SiteRecommendationEngine(advisor=advisor, strategy=strategy)

        # Run recommendation supporting zones or linear_production strategy
        result = engine.generate(site, placement_mode=payload.placement_mode)

        logger.info(
            "run_recommendation: completed — mode=%s, score=%.1f, readiness=%s, "
            "placements=%d, violations=%d, provider=%s.",
            payload.placement_mode,
            result.score_summary.factory_score,
            result.score_summary.factory_readiness,
            len(result.placement_result.placements),
            len(result.constraint_report.violations),
            result.ai_provider_used,
        )

        return _result_to_response(result)

    except Exception as exc:  # noqa: BLE001
        logger.error(
            "run_recommendation: unhandled error — %s", exc, exc_info=True
        )
        return SiteRecommendationResponse(
            placements=[],
            constraint_report=ConstraintReportSchema(
                violations=[
                    ConstraintViolationSchema(
                        machine_code="*",
                        rule="SERVICE_ERROR",
                        description=f"Service error: {exc}",
                    )
                ],
                passed=False,
            ),
            score_summary=FactoryScoreSummarySchema(
                factory_score=0.0,
                factory_readiness="NOT READY",
                details={"error": str(exc)},
            ),
            zones_used=[],
            ai_provider_used="fallback",
        )


def run_equipment_import(file: UploadFile) -> ImportResultResponse:
    """Process uploaded equipment XLSX/CSV file and return imported specs."""
    suffix = Path(file.filename or "").suffix.lower()
    
    # Save the file temporarily in a secure directory inside the workspace
    temp_dir = Path(tempfile.gettempdir())
    temp_path = temp_dir / f"eq_import_{os.getpid()}{suffix}"
    
    try:
        with temp_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        if suffix == ".xlsx":
            machines_tuple = equipment_importer.import_from_xlsx(temp_path)
        elif suffix == ".csv":
            machines_tuple = equipment_importer.import_from_csv(temp_path)
        else:
            raise ValueError(f"Unsupported file format '{suffix}'. Please upload .xlsx or .csv.")
            
        warnings = getattr(machines_tuple, "warnings", [])
        
        schemas = [
            ImportedMachineSchema(
                code=m.code,
                footprint_m=m.footprint_m,
                power_kw=m.power_kw,
                phase=m.phase,
                label=m.label,
                assigned_area=m.assigned_area,
                fire_class=m.fire_class,
                clearance_service_m=m.clearance_service_m,
                category=m.category,
            )
            for m in machines_tuple
        ]
        
        # Calculate distinct input rows vs quantity-expanded rows
        # The spreadsheet row IDs can be found from base machine code names (before dash)
        unique_bases = len({m.code.split("-")[0] for m in machines_tuple})
        
        return ImportResultResponse(
            machines=schemas,
            warnings=warnings,
            total_parsed=unique_bases,
            total_expanded=len(schemas),
        )
        
    finally:
        # Clean up temp file
        if temp_path.exists():
            temp_path.unlink()


def extract_site_pdf(file: UploadFile) -> PDFExtractionResponse:
    """Renders page 1 of site layout PDF and calls Gemini Vision for boundary discovery."""
    suffix = Path(file.filename or "").suffix.lower()
    if suffix != ".pdf":
        raise ValueError("Please upload a valid PDF site plan layout.")
        
    temp_dir = Path(tempfile.gettempdir())
    temp_path = temp_dir / f"pdf_layout_{os.getpid()}.pdf"
    
    try:
        with temp_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Call AI vision extractor
        draft = pdf_site_reader.extract_site_geometry(temp_path)
        
        # Build base64 preview of page 1 for the frontend
        import pypdfium2 as pdfium
        with pdfium.PdfDocument(str(temp_path)) as doc:
            page = doc[0]
            bitmap = page.render(scale=2)
            pil_img = bitmap.to_pil()
        
        img_buffer = io.BytesIO()
        pil_img.save(img_buffer, format="PNG")
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode("utf-8")
        
        if draft.status == "EXTRACTION_FAILED" or len(draft.boundary.polygon) < 3:
            # If the extraction soft-failed, return None for boundary schema
            # But still supply the base64 preview of page 1 and original error string if any
            return PDFExtractionResponse(
                boundary=None,
                confidence=0.0,
                status="EXTRACTION_FAILED",
                raw_text=draft.raw_text if draft.raw_text else f"data:image/png;base64,{img_base64}",
            )

        sub_bounds: dict[str, list[tuple[float, float]]] = {}
        for name, poly in draft.boundary.sub_boundaries.items():
            sub_bounds[name] = [list(pt) for pt in poly]  # type: ignore[misc]
            
        boundary_schema = SiteBoundarySchema(
            polygon=[list(pt) for pt in draft.boundary.polygon],  # type: ignore[misc]
            setbacks_m=draft.boundary.setbacks_m,
            utilities=draft.boundary.utilities,
            sub_boundaries=sub_bounds,
        )
        
        return PDFExtractionResponse(
            boundary=boundary_schema,
            confidence=draft.confidence,
            status=draft.status,
            raw_text=f"data:image/png;base64,{img_base64}",  # send preview data URI
        )
        
    finally:
        if temp_path.exists():
            temp_path.unlink()
