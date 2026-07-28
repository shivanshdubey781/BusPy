from __future__ import annotations

import json
from pathlib import Path

from fastapi import HTTPException
from pydantic import ValidationError

from app.repositories.engineering_repository import EngineeringRepository
from app.svg.metadata_generator import SvgMetadataGenerator
from app.svg.metadata_models import SvgMetadataDocument, SvgValidationReport
from app.svg.metadata_validator import SvgMetadataValidator


class SvgMetadataLoader:
    def __init__(self, project_root: Path | None = None) -> None:
        self.project_root = project_root or Path(__file__).resolve().parents[3]
        self.metadata_path = self.project_root / "output" / "ga001.metadata.json"
        self.validation_path = self.project_root / "output" / "metadata_validation.json"
        self.svg_path = self.project_root / "output" / "ga001.svg"
        self.generator = SvgMetadataGenerator(EngineeringRepository(self.project_root), self.project_root)
        self.validator = SvgMetadataValidator()

    def ensure_metadata(self) -> SvgMetadataDocument:
        if not self.svg_path.exists():
            raise HTTPException(status_code=404, detail="Factory layout SVG is not available.")
        if not self.metadata_path.exists():
            metadata = self.generator.write(self.metadata_path)
            self.validator.write_report(metadata, self.svg_path, self.validation_path)
            return metadata
        try:
            payload = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            metadata = SvgMetadataDocument.model_validate(payload)
        except json.JSONDecodeError as exc:
            raise HTTPException(status_code=400, detail="Invalid metadata JSON.") from exc
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail="Metadata JSON failed schema validation.") from exc

        report = self.validator.write_report(metadata, self.svg_path, self.validation_path)
        if report.duplicate_guids or report.duplicate_svg_ids:
            raise HTTPException(status_code=409, detail="Metadata contains duplicate GUID or svg_id values.")
        return metadata

    def validation_report(self) -> SvgValidationReport:
        metadata = self.ensure_metadata()
        return self.validator.write_report(metadata, self.svg_path, self.validation_path)
