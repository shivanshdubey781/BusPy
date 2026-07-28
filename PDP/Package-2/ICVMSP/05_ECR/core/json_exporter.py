"""Central JSON export utilities."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _timestamp() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat()


class JSONExporter:
    def write(self, path: str | Path, payload: dict[str, Any], *, metadata: dict[str, Any] | None = None) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        document = dict(payload)
        if metadata:
            document.setdefault("metadata", {}).update(metadata)
        path.write_text(json.dumps(document, indent=2, ensure_ascii=False), encoding="utf-8")

    def envelope(
        self,
        payload: dict[str, Any],
        *,
        engine_id: str,
        engine_version: str,
        architecture_version: str,
        architecture_status: str,
        processing_timestamp: str | None = None,
    ) -> dict[str, Any]:
        return {
            "engine_id": engine_id,
            "engine_version": engine_version,
            "architecture_version": architecture_version,
            "architecture_status": architecture_status,
            "processing_timestamp": processing_timestamp or _timestamp(),
            **payload,
        }
