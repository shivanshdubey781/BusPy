"""
Tests for engine/site_recommendation/pdf_site_reader.py
"""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch
import pytest

from engine.site_recommendation.pdf_site_reader import extract_site_geometry


# Path to actual PDF plan in project
REAL_PDF_PATH = Path(r"C:\Users\Shivansh Dubey\OneDrive\Desktop\buspy\PDP\Package-2\ICVMSP\01_Master_Inputs\Drawings\SITE PLAN SP6-69 GHILOTH.pdf")


class TestPdfSiteReader:

    @patch("google.generativeai.list_models")
    @patch("google.generativeai.GenerativeModel")
    def test_extract_site_geometry_success_with_mocked_gemini(
        self, mock_gen_model, mock_list_models, monkeypatch
    ):
        # Setup mock environment API key safely using monkeypatch
        monkeypatch.setenv("GEMINI_API_KEY", "fake-api-key")

        # Mock list_models returns
        mock_model_info = MagicMock()
        mock_model_info.name = "models/gemini-2.0-flash"
        mock_list_models.return_value = [mock_model_info]

        # Mock GenerativeModel behavior
        mock_response = MagicMock()
        mock_response.text = json.dumps({
            "polygon": [[0, 0], [100, 0], [100, 80], [0, 80]],
            "sub_boundaries": {
                "Fabrication Shop": [[5, 5], [45, 5], [45, 40], [5, 40]],
                "Welding Shop": [[50, 5], [95, 5], [95, 40], [50, 40]]
            },
            "setbacks_m": {"north": 2.0, "south": 2.0, "east": 2.0, "west": 2.0},
            "confidence": 0.95
        })
        
        mock_instance = MagicMock()
        mock_instance.generate_content.return_value = mock_response
        mock_gen_model.return_value = mock_instance

        # Call the vision extractor
        assert REAL_PDF_PATH.exists(), "Test PDF must exist on disk for pypdfium2 rendering"
        result = extract_site_geometry(REAL_PDF_PATH)

        # Assert status is draft and metadata parsed correctly
        assert result.status == "DRAFT_NEEDS_REVIEW"
        assert result.confidence == 0.95
        assert result.boundary.polygon == ((0.0, 0.0), (100.0, 0.0), (100.0, 80.0), (0.0, 80.0))
        assert "Fabrication Shop" in result.boundary.sub_boundaries
        assert result.boundary.setbacks_m["north"] == 2.0

        # Assert that list_models and GenerativeModel were called
        mock_list_models.assert_called_once()
        mock_gen_model.assert_called_with("models/gemini-2.0-flash")

    @patch("google.generativeai.list_models")
    @patch("google.generativeai.GenerativeModel")
    def test_extract_site_geometry_fails_soft_on_api_error(
        self, mock_gen_model, mock_list_models, monkeypatch
    ):
        monkeypatch.setenv("GEMINI_API_KEY", "fake-api-key")
        mock_list_models.return_value = []

        # GenerativeModel raises exception (e.g. Rate limit, network down)
        mock_instance = MagicMock()
        mock_instance.generate_content.side_effect = Exception("Quota exceeded")
        mock_gen_model.return_value = mock_instance

        # Check soft-fail
        result = extract_site_geometry(REAL_PDF_PATH)
        assert result.status == "EXTRACTION_FAILED"
        assert result.confidence == 0.0
        assert "Quota exceeded" in result.raw_text

    def test_extract_site_geometry_fails_soft_when_no_api_key(self, monkeypatch):
        # Delete API key from env
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)

        # Check soft-fail
        result = extract_site_geometry(REAL_PDF_PATH)
        assert result.status == "EXTRACTION_FAILED"
        assert result.confidence == 0.0
        assert "Gemini API key is not configured" in result.raw_text
