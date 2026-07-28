# SVG-001 Interactive Factory Layout Viewer

Module SVG-001 replaces the ENG-001 placeholder with a frontend-only interactive Factory Layout Viewer. Architecture Version 1.3.0 remains frozen.

## Architecture

The viewer is mounted inside the Engineering Workspace center panel. It loads SVG from `GET /api/layout`, uses SVG metadata for object identity, and uses the existing ENG-001 REST dataset to populate the Engineering Tree and Details Panel.

The backend endpoint only serves the SVG artifact as `image/svg+xml`. It performs no calculations and does not modify analytics, KPI, PMDB, repositories, JSON outputs, or engineering REST payloads.

## Metadata Standard

Clickable SVG objects must expose all identity attributes:

```xml
<g id="BLDG_A" data-type="building" data-code="BLDG_A" data-name="Main Assembly"></g>
<g id="DEPT_101" data-type="department" data-code="ASSY" data-name="Assembly"></g>
<g id="EQP_001" data-type="equipment" data-code="CNC001" data-name="CNC Machine"></g>
```

The viewer uses only `id`, `data-type`, `data-code`, and `data-name`. It does not infer objects from colors, labels, coordinates, or geometry.

## Component Diagram

- `EngineeringPage`
- `EngineeringWorkspaceProvider`
- `EngineeringTree`
- `FactoryLayoutViewer`
- `DetailsPanel`
- `layoutApi.getFactoryLayoutSvg`
- `GET /api/layout`

## Event Flow

1. `FactoryLayoutViewer` loads SVG from `/api/layout`.
2. Metadata-bearing SVG objects receive focus and button semantics.
3. SVG click or keyboard activation reads metadata from the target object.
4. `selectMetadataItem` matches the object to REST-loaded engineering records.
5. Engineering Tree and Details Panel update from shared context.
6. Global search highlights and centers matching metadata objects.

## Viewer Controls

- Zoom in and zoom out
- Mouse wheel zoom
- Pan
- Reset view
- Fit to screen
- Fullscreen
- Metadata search
- Layer visibility controls
- Export SVG
- Export PNG

## Future Digital Twin Integration

SVG-001 is designed as the foundation for DTW-001 Digital Twin, IoT overlays, live sensor status, heat maps, maintenance indicators, equipment health, and AI Advisor. Future overlays should attach to metadata identities and consume approved REST or streaming endpoints without changing the viewer layout.
