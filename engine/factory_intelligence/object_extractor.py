"""
Factory Intelligence

Object Extractor.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .digital_factory_model import FactoryObject


@dataclass(frozen=True, slots=True)
class ExtractionResult:
    objects: tuple[FactoryObject, ...]
    metadata: dict[str, Any]


class ObjectExtractor:
    def extract(self, layout_source, annotations):
        annotation_data = self._normalize_annotations(annotations)
        objects = tuple(
            self._build_object(record, index)
            for index, record in enumerate(annotation_data.get("objects", []), start=1)
        )

        return ExtractionResult(
            objects=objects,
            metadata={
                "annotation_count": len(objects),
                "source_format": getattr(layout_source, "format", ""),
                "source_path": getattr(layout_source, "path", ""),
            },
        )

    def _build_object(self, record, index):
        object_id = str(self._read_field(record, "object_id", "id", default=f"OBJ-{index:03d}"))
        object_type = str(self._read_field(record, "object_type", "type", default="Unknown"))
        geometry = self._read_field(record, "geometry", default={}) or {}
        layer = str(self._read_field(record, "layer", default="Unassigned"))
        coordinates = tuple(
            tuple(float(value) for value in point)
            for point in self._read_field(record, "coordinates", default=()) or ()
        )
        area = self._read_number(record, "area", default=None)
        length = self._read_number(record, "length", default=None)
        relationships = self._normalize_relationships(self._read_field(record, "relationships", default={}) or {})
        metadata = self._read_field(record, "metadata", default={}) or {}

        return FactoryObject(
            object_id=object_id,
            object_type=object_type,
            geometry=dict(geometry),
            layer=layer,
            coordinates=coordinates,
            area=area,
            length=length,
            relationships=relationships,
            metadata=dict(metadata),
        )

    def _normalize_annotations(self, annotations):
        if annotations is None:
            return {"objects": []}
        if isinstance(annotations, Mapping):
            return dict(annotations)
        if isinstance(annotations, list):
            return {"objects": list(annotations)}
        return {"objects": []}

    def _normalize_relationships(self, relationships):
        normalized = {}
        for key, value in relationships.items():
            if isinstance(value, (list, tuple)):
                normalized[str(key)] = tuple(str(item) for item in value)
            elif value is None:
                normalized[str(key)] = tuple()
            else:
                normalized[str(key)] = (str(value),)
        return normalized

    def _read_field(self, record, *names, default=None):
        for name in names:
            if isinstance(record, Mapping) and name in record:
                value = record[name]
                if value is not None and value != "":
                    return value
            if hasattr(record, name):
                value = getattr(record, name)
                if value is not None and value != "":
                    return value
        return default

    def _read_number(self, record, *names, default=None):
        value = self._read_field(record, *names, default=default)
        if value is None or value == "":
            return default
        try:
            return float(value)
        except (TypeError, ValueError):
            return default
