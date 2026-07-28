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
        "You are an industrial site plan layout assistant.\n"
        "Your task is to analyze the attached site plan image and extract its physical dimensions and boundaries.\n"
        "Respond with ONLY a JSON object containing the following keys (no markdown code blocks, no trailing text):\n"
        "  - \"polygon\": list of [x, y] coordinates in metres representing the outer plot boundary vertices.\n"
        "  - \"sub_boundaries\": dictionary mapping named shop or phase zones to their polygon vertices (e.g. {\"Fabrication Shop\": [[0,0], [20,0], [20,10], [0,10]]}).\n"
        "  - \"setbacks_m\": dictionary of direction setback distances in metres (e.g. {\"north\": 3.0, \"south\": 3.0, \"east\": 1.5, \"west\": 1.5}).\n"
        "  - \"confidence\": a self-reported confidence level float between 0.0 and 1.0.\n\n"
        "If you cannot determine the exact polygon, estimate based on annotations in the drawing."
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
        
        boundary = SiteBoundary(
            polygon=polygon,
            setbacks_m=setbacks_m,
            sub_boundaries=sub_boundaries,
        )
        
        confidence = float(data.get("confidence", 0.8))
        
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
