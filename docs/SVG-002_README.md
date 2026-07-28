# SVG-002 SVG Metadata Generator & Mapping Framework

SVG-002 creates the metadata layer that links engineering objects to SVG graphics without manual SVG editing. Architecture Version 1.3.0 remains frozen.

## Architecture

Backend modules:

- `backend/app/svg/metadata_models.py`: typed metadata and validation report contracts
- `backend/app/svg/metadata_generator.py`: repository-driven metadata generator
- `backend/app/svg/svg_mapper.py`: stable ID and SVG metadata utilities
- `backend/app/svg/metadata_validator.py`: duplicate, missing, and unused mapping checks
- `backend/app/svg/metadata_loader.py`: API-facing loader, generator, and report coordinator

Frontend modules:

- `frontend/src/engineering/metadata/metadataTypes.ts`
- `frontend/src/engineering/metadata/metadataService.ts`
- `FactoryLayoutViewer` loads SVG plus metadata JSON and links objects by `svg_id`

## Metadata Format

Generated file: `output/ga001.metadata.json`

```json
{
  "version": "1.0",
  "layout": "GA001",
  "generated_at": "2026-07-21T00:00:00Z",
  "objects": [
    {
      "svg_id": "EQP_001",
      "guid": "EQP-000001",
      "type": "equipment",
      "code": "CNC001",
      "name": "CNC Machine",
      "building": "BLDG_A",
      "department": "ASSY",
      "status": "ACTIVE"
    }
  ]
}
```

## GUID Strategy

GUIDs are generated deterministically from engineering object type and sorted repository order:

- `BLD-000001`
- `DEP-000001`
- `EQP-000001`

The GUID is the permanent engineering identity. Names, codes, and SVG IDs may evolve, but downstream systems should retain GUIDs when migrating metadata.

## Validation Workflow

Generated validation file: `output/metadata_validation.json`

Validation detects:

- Duplicate GUIDs
- Duplicate `svg_id` values
- Metadata objects missing from SVG
- SVG metadata objects unused by metadata JSON
- Missing SVG
- Invalid metadata JSON

The current `ga001.svg` has no metadata-bearing SVG IDs, so the report intentionally contains missing mapping warnings. This is expected until the SVG production pipeline emits graphic element IDs that match metadata `svg_id` values.

## REST API

- `GET /api/layout`: returns SVG
- `GET /api/layout/metadata`: returns `ga001.metadata.json`, generating it if absent
- `GET /api/layout/metadata/validation`: returns validation report, generating it if absent

The endpoints serve viewer data only. They do not perform engineering calculations or modify analytics, PMDB, KPI, repository contracts, or REST payload formats.

## Viewer Flow

1. Load SVG from `/api/layout`.
2. Load metadata JSON from `/api/layout/metadata`.
3. If an SVG object has embedded `data-type`, `data-code`, and `data-name`, use embedded metadata.
4. Otherwise, use metadata JSON by matching SVG DOM `id` to metadata `svg_id`.
5. Selection updates ENG-001 context, Engineering Tree, and Details Panel.

## Future Digital Twin Integration

The metadata document is reusable by Digital Twin, IoT overlays, live sensor visualization, heat maps, maintenance, asset register workflows, AI Advisor, and CAD integration. Future modules should attach runtime data by GUID and render overlays by `svg_id`.
