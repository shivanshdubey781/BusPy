"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — API Router

Description:
Defines the FastAPI router for the site recommendation feature.
Supports layout analysis, bulk equipment list uploads, and PDF vision extraction.

Version:
0.7.0-beta add-on v2
-------------------------------------------------------
"""

from fastapi import APIRouter, File, UploadFile

from app.schemas.site_recommendation import (
    ImportResultResponse,
    PDFExtractionResponse,
    SiteInputRequest,
    SiteRecommendationResponse,
)
from app.services.site_recommendation_service import (
    extract_site_pdf,
    run_equipment_import,
    run_recommendation,
)

router = APIRouter(prefix="/site-recommendation")


@router.post(
    "/analyze",
    response_model=SiteRecommendationResponse,
    summary="Analyze site and generate machine placement recommendations",
    description=(
        "Accepts a site boundary and list of machine specifications. "
        "Returns AI-suggested zone layout, constraint-aware machine placements, "
        "constraint violation report, and factory intelligence score."
    ),
    tags=["site-recommendation"],
)
def analyze(payload: SiteInputRequest) -> SiteRecommendationResponse:
    """Generate site placement recommendations.

    Falls back to deterministic rule-based zoning if no AI API key is
    configured or if the provider call fails.  Never raises an unhandled
    exception.
    """
    return run_recommendation(payload)


@router.post(
    "/import-equipment",
    response_model=ImportResultResponse,
    summary="Parse equipment specs list from XLSX/CSV file",
    description="Reads standard rows from Equipment Master and returns a reviewable list of MachineSpecs.",
    tags=["site-recommendation"],
)
def import_equipment(file: UploadFile = File(...)) -> ImportResultResponse:
    """Import and expand equipment specs from spreadsheet."""
    return run_equipment_import(file)


@router.post(
    "/extract-site-pdf",
    response_model=PDFExtractionResponse,
    summary="Extract plot boundaries and shop zones from layout drawing PDF",
    description="Uses pypdfium2 to render and Gemini Vision AI to draft boundary lines.",
    tags=["site-recommendation"],
)
def extract_pdf(file: UploadFile = File(...)) -> PDFExtractionResponse:
    """Discover site geometry draft from drawing layout PDF."""
    return extract_site_pdf(file)
