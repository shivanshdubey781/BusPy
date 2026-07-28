"""
Factory Intelligence

Layout Reader.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET
import json
import mimetypes

try:
    from PIL import Image
except Exception:  # pragma: no cover - optional dependency
    Image = None

from .digital_factory_model import LayoutSource


SUPPORTED_FORMATS = {".jpeg", ".jpg", ".png", ".svg", ".pdf"}


@dataclass(frozen=True, slots=True)
class LayoutReaderResult:
    source: LayoutSource
    annotations: dict[str, Any]
    metadata: dict[str, Any]


class LayoutReader:
    def read(self, layout_path, annotations_path=None):
        path = Path(layout_path)
        if not path.exists():
            raise FileNotFoundError(path)

        source = self._read_source(path)
        annotations = self._read_annotations(annotations_path, path)
        metadata = dict(source.metadata)
        metadata["annotations"] = annotations

        return LayoutReaderResult(
            source=LayoutSource(
                path=str(path),
                format=source.format,
                supported=source.supported,
                size_bytes=source.size_bytes,
                width=source.width,
                height=source.height,
                checksum=source.checksum,
                metadata=metadata,
            ),
            annotations=annotations,
            metadata=metadata,
        )

    def _read_source(self, path: Path):
        suffix = path.suffix.casefold()
        supported = suffix in SUPPORTED_FORMATS
        size_bytes = path.stat().st_size
        checksum = self._checksum(path)
        width, height = self._dimensions(path)
        metadata = {
            "filename": path.name,
            "stem": path.stem,
            "extension": suffix,
            "mime_type": mimetypes.guess_type(path.name)[0] or "",
        }
        if suffix == ".pdf":
            metadata["mode"] = "future"
        return LayoutSource(
            path=str(path),
            format=suffix.lstrip(".").upper() or "UNKNOWN",
            supported=supported,
            size_bytes=size_bytes,
            width=width,
            height=height,
            checksum=checksum,
            metadata=metadata,
        )

    def _dimensions(self, path: Path):
        suffix = path.suffix.casefold()
        if suffix in {".jpg", ".jpeg", ".png"} and Image is not None:
            try:
                with Image.open(path) as image:
                    return float(image.width), float(image.height)
            except Exception:
                return None, None
        if suffix == ".svg":
            try:
                root = ET.parse(path).getroot()
                width = self._parse_length(root.get("width"))
                height = self._parse_length(root.get("height"))
                return width, height
            except Exception:
                return None, None
        return None, None

    def _parse_length(self, value):
        if value is None:
            return None
        cleaned = "".join(ch for ch in str(value) if (ch.isdigit() or ch in ".-"))
        try:
            return float(cleaned)
        except ValueError:
            return None

    def _checksum(self, path: Path):
        digest = sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def _read_annotations(self, annotations_path, layout_path: Path):
        candidates = []
        if annotations_path is not None:
            candidates.append(Path(annotations_path))
        sidecar = layout_path.with_suffix(".annotations.json")
        candidates.append(sidecar)

        for candidate in candidates:
            if candidate.exists():
                with candidate.open("r", encoding="utf-8") as handle:
                    return json.load(handle)

        return {}
