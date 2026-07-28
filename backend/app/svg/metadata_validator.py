from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from app.svg.metadata_models import SvgMetadataDocument, SvgValidationReport
from app.svg.svg_mapper import extract_metadata_svg_ids


class SvgMetadataValidator:
    def validate(self, metadata: SvgMetadataDocument, svg_path: Path | None = None) -> SvgValidationReport:
        guid_counts = Counter(item.guid for item in metadata.objects)
        svg_id_counts = Counter(item.svg_id for item in metadata.objects)
        duplicate_guids = sorted([value for value, count in guid_counts.items() if count > 1])
        duplicate_svg_ids = sorted([value for value, count in svg_id_counts.items() if count > 1])

        svg_ids = extract_metadata_svg_ids(svg_path) if svg_path else set()
        metadata_ids = {item.svg_id for item in metadata.objects}
        mapped = sorted(metadata_ids & svg_ids)
        missing = sorted(metadata_ids - svg_ids)
        unused = sorted(svg_ids - metadata_ids)

        warnings: list[str] = []
        errors: list[str] = []
        if svg_path and not svg_path.exists():
            errors.append("Missing SVG file.")
        if not svg_ids:
            warnings.append("No metadata-bearing SVG objects found.")
        if missing:
            warnings.append(f"{len(missing)} metadata objects do not have matching SVG objects.")
        if unused:
            warnings.append(f"{len(unused)} SVG objects are not present in metadata.")
        if duplicate_guids:
            errors.append("Duplicate GUID values detected.")
        if duplicate_svg_ids:
            errors.append("Duplicate svg_id values detected.")

        return SvgValidationReport(
            layout=metadata.layout,
            generated_at=datetime.now(timezone.utc),
            mapped_objects=mapped,
            missing_objects=missing,
            duplicate_guids=duplicate_guids,
            duplicate_svg_ids=duplicate_svg_ids,
            unused_svg_objects=unused,
            warnings=warnings,
            errors=errors,
        )

    def write_report(self, metadata: SvgMetadataDocument, svg_path: Path, output_path: Path) -> SvgValidationReport:
        report = self.validate(metadata, svg_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report.model_dump(mode="json"), indent=2), encoding="utf-8")
        return report
