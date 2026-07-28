import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.main import create_app
from app.svg.metadata_models import SvgMetadataDocument, SvgMetadataObject
from app.svg.metadata_validator import SvgMetadataValidator


def test_metadata_generator_api_returns_layout_metadata() -> None:
    client = TestClient(create_app())

    response = client.get("/api/layout/metadata")

    assert response.status_code == 200
    payload = response.json()
    assert payload["version"] == "1.0"
    assert payload["layout"] == "GA001"
    assert payload["objects"]
    assert {"svg_id", "guid", "type", "code", "name", "status"} <= set(payload["objects"][0])


def test_metadata_validation_api_returns_report() -> None:
    client = TestClient(create_app())

    response = client.get("/api/layout/metadata/validation")

    assert response.status_code == 200
    payload = response.json()
    assert "mapped_objects" in payload
    assert "missing_objects" in payload
    assert "duplicate_guids" in payload
    assert "duplicate_svg_ids" in payload
    assert "warnings" in payload
    assert "errors" in payload


def test_validator_detects_duplicate_guid_and_svg_id() -> None:
    metadata = SvgMetadataDocument(
        layout="GA001",
        generated_at="2026-07-21T00:00:00Z",
        objects=[
            SvgMetadataObject(svg_id="EQP_001", guid="EQP-000001", type="equipment", code="CNC001", name="CNC Machine"),
            SvgMetadataObject(svg_id="EQP_001", guid="EQP-000001", type="equipment", code="CNC002", name="Second Machine"),
        ],
    )

    report = SvgMetadataValidator().validate(metadata)

    assert report.duplicate_guids == ["EQP-000001"]
    assert report.duplicate_svg_ids == ["EQP_001"]
    assert report.errors


def test_generated_metadata_files_exist() -> None:
    project_root = Path(__file__).resolve().parents[1]

    assert (project_root / "output" / "ga001.metadata.json").exists()
    assert (project_root / "output" / "metadata_validation.json").exists()
