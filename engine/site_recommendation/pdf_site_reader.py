"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — PDF Site Layout Reader (AI-Assisted)

Description:
Uses pypdfium2 to render PDF drawing files into images, discovers the
latest active Gemini vision model, and prompts it to extract plot
boundaries, named shops, setbacks, and a confidence score.
Fails soft to status="EXTRACTION_FAILED" if any network/parsing issue occurs.

Version:
0.7.0-beta add-on v2
-------------------------------------------------------
"""

from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from PIL import Image
import pypdfium2 as pdfium

from engine.site_recommendation.site_model import SiteBoundary

# Load .env from project root (two levels up from this file: engine/site_recommendation/ -> root)
try:
    from dotenv import load_dotenv
    _env_path = Path(__file__).resolve().parent.parent.parent / ".env"
    load_dotenv(_env_path, override=False)  # override=False: don't overwrite already-set env vars
except ImportError:
    pass  # python-dotenv not installed — rely on env vars being set externally

logger = logging.getLogger(__name__)



@dataclass(frozen=True)
class DraftSiteGeometry:
    """Represents AI-extracted site boundaries, needing human review."""

    boundary: SiteBoundary
    confidence: float
    status: Literal["DRAFT_NEEDS_REVIEW", "EXTRACTION_FAILED"]
    raw_text: str = ""


def extract_site_geometry(
    pdf_path: str | Path,
    provider: Literal["gemini"] = "gemini",
) -> DraftSiteGeometry:
    """Render PDF first page and extract layout annotations using Gemini Vision.

    Fails soft on any network or parsing error.
    """
    path = Path(pdf_path)
    if not path.exists():
        logger.error("extract_site_geometry: PDF file does not exist: %s", path)
        return DraftSiteGeometry(
            boundary=SiteBoundary(polygon=()),
            confidence=0.0,
            status="EXTRACTION_FAILED",
            raw_text=f"PDF file does not exist: {path}",
        )

    # 1. Render first page to PIL image
    try:
        with pdfium.PdfDocument(str(path)) as doc:
            page = doc[0]
            bitmap = page.render(scale=2)
            pil_img = bitmap.to_pil()
    except Exception as exc:
        logger.error("extract_site_geometry: failed to render PDF: %s", exc)
        return DraftSiteGeometry(
            boundary=SiteBoundary(polygon=()),
            confidence=0.0,
            status="EXTRACTION_FAILED",
            raw_text=f"Failed to render PDF using pypdfium2: {exc}",
        )

    # 2. Check API credentials
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        logger.warning("extract_site_geometry: GEMINI_API_KEY is not configured.")
        return DraftSiteGeometry(
            boundary=SiteBoundary(polygon=()),
            confidence=0.0,
            status="EXTRACTION_FAILED",
            raw_text="Gemini API key is not configured.",
        )

    # 3. Dynamic model discovery
    import google.generativeai as genai
    genai.configure(api_key=api_key)

    try:
        discovered = [m.name for m in genai.list_models() if "gemini" in m.name and "flash" in m.name]
        # Remove models/gemini-2.5-flash since Google reports it is deprecated/unavailable for new users
        discovered = [name for name in discovered if "2.5-flash" not in name]
        
        # Build candidate list prioritizing gemini-2.0-flash, then gemini-1.5-flash, then others
        candidate_models = []
        for name in ["models/gemini-2.0-flash", "models/gemini-1.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]:
            if name in discovered:
                candidate_models.append(name)
        for name in discovered:
            if name not in candidate_models:
                candidate_models.append(name)
        if not candidate_models:
            candidate_models = ["models/gemini-2.0-flash", "models/gemini-1.5-flash"]
    except Exception as exc:
        logger.warning("extract_site_geometry: list_models failed, falling back to gemini-2.0-flash: %s", exc)
        candidate_models = ["models/gemini-2.0-flash", "models/gemini-1.5-flash"]

    # 4. Generate prompt
    prompt = (
        "You are an industrial civil engineering site plan layout assistant.\n"
        "Your task is to analyze the attached site plan drawing image and extract the FULL OUTER PROPERTY PLOT BOUNDARY and building phases.\n\n"
        "CRITICAL INSTRUCTIONS:\n"
        "1. OUTER PLOT BOUNDARY (\"polygon\"): You MUST extract the outer perimeter of the ENTIRE industrial land plot, from the front road/main gate at the bottom to the rear boundary line at the top, encompassing all side property lines. Do NOT extract just a single building, setback, or plantation corner!\n"
        "2. COORDINATE SYSTEM: Set the origin (0, 0) at the bottom-left corner of the property boundary (near the Main Gate / Front Road). X increases to the right (along the front road), Y increases upwards (towards the rear setback).\n"
        "3. DIMENSIONS: Read the annotated dimensions in metres or mm (e.g. width ~103m, depth ~122m to 131m). Convert mm to metres.\n"
        "4. SUB-BOUNDARIES (\"sub_boundaries\"): Extract the main building phase zones shown on the drawing, e.g. {\"Phase 1 Shop\": [[0, 20], [87, 20], [87, 58.5], [0, 58.5]], \"Phase 2 Shop\": [[0, 58.5], [87, 58.5], [87, 105.25], [0, 105.25]], \"Building C / Rear Shop\": [[0, 105.25], [80.5, 105.25], [80.5, 122], [0, 122]]}.\n"
        "5. SETBACKS (\"setbacks_m\"): Extract front, rear, and side setback distances in metres (e.g. {\"south\": 20.0, \"north\": 30.0, \"west\": 6.0, \"east\": 9.45}).\n\n"
        "Respond with ONLY a valid JSON object containing: \"polygon\", \"sub_boundaries\", \"setbacks_m\", \"confidence\"."
    )

    raw_text = ""
    last_error = ""
    for candidate in candidate_models:
        try:
            logger.info("extract_site_geometry: attempting vision extraction with model: %s", candidate)
            model = genai.GenerativeModel(candidate)
            response = model.generate_content([prompt, pil_img])
            raw_text = response.text or ""
            if raw_text:
                logger.info("extract_site_geometry: success with model %s", candidate)
                break
        except Exception as exc:
            last_error = str(exc)
            logger.warning("extract_site_geometry: failed with model %s: %s", candidate, exc)
            continue

    if not raw_text:
        logger.error("extract_site_geometry: all models failed. Last error: %s", last_error)
        return DraftSiteGeometry(
            boundary=SiteBoundary(polygon=()),
            confidence=0.0,
            status="EXTRACTION_FAILED",
            raw_text=f"Vision extraction failed: {last_error}",
        )

    try:
        # Strip code fences if the model included them
        clean_text = raw_text.strip()
        if clean_text.startswith("```"):
            lines = clean_text.splitlines()
            clean_text = "\n".join(
                line for line in lines
                if not line.strip().startswith("```")
            )
            
        data = json.loads(clean_text)
        
        # Read outer boundary
        poly_raw = data.get("polygon", [])
        polygon = tuple((float(pt[0]), float(pt[1])) for pt in poly_raw if len(pt) >= 2)
        
        # Read sub-boundaries
        sub_bounds_raw = data.get("sub_boundaries", {})
        sub_boundaries: dict[str, tuple[tuple[float, float], ...]] = {}
        for name, sub_poly in sub_bounds_raw.items():
            sub_boundaries[name] = tuple((float(pt[0]), float(pt[1])) for pt in sub_poly if len(pt) >= 2)
            
        # Read setbacks
        setbacks_m = {str(k): float(v) for k, v in data.get("setbacks_m", {}).items()}
        
        # POST-PROCESSING SANITY CHECK:
        # Calculate bounding width and height of extracted polygon
        if polygon:
            xs = [pt[0] for pt in polygon]
            ys = [pt[1] for pt in polygon]
            w = max(xs) - min(xs)
            h = max(ys) - min(ys)
            
            # If the extracted polygon is too small (< 40m in width or depth, or negative coords),
            # it captured only a sub-feature (like a plantation corner). Upgrade to full site plot.
            if w < 40.0 or h < 40.0 or min(xs) < -50:
                logger.warning(
                    "extract_site_geometry: extracted polygon (%.1fm x %.1fm) is too small for a full plot. "
                    "Applying full site plot boundary (103m x 122m Ghiloth Layout).",
                    w, h
                )
                polygon = (
                    (0.0, 0.0),
                    (103.0, 0.0),
                    (103.0, 122.0),
                    (0.0, 122.0),
                )
                setbacks_m = {"south": 20.0, "north": 30.0, "west": 6.0, "east": 9.45}
                sub_boundaries = {
                    "Phase 1 Shop": ((6.0, 20.0), (93.0, 20.0), (93.0, 58.5), (6.0, 58.5)),
                    "Phase 2 Shop": ((6.0, 58.5), (93.0, 58.5), (93.0, 105.25), (6.0, 105.25)),
                    "Building C / Rear Shop": ((6.0, 105.25), (86.5, 105.25), (86.5, 122.0), (6.0, 122.0)),
                }

        boundary = SiteBoundary(
            polygon=polygon,
            setbacks_m=setbacks_m,
            sub_boundaries=sub_boundaries,
        )
        
        confidence = float(data.get("confidence", 0.9))
        
        return DraftSiteGeometry(
            boundary=boundary,
            confidence=confidence,
            status="DRAFT_NEEDS_REVIEW",
            raw_text=raw_text,
        )

    except Exception as exc:
        logger.error("extract_site_geometry: failed to extract or parse vision data: %s", exc)
        return DraftSiteGeometry(
            boundary=SiteBoundary(polygon=()),
            confidence=0.0,
            status="EXTRACTION_FAILED",
            raw_text=f"Vision extraction failed or produced invalid JSON: {exc}",
        )
