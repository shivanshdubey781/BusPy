# ENG-001 Engineering Workspace

Module ENG-001 provides the primary engineering navigation workspace for BusPy Enterprise. It is a frontend-only workspace mounted at `/engineering` and keeps Architecture Version 1.3.0 frozen.

## Architecture

The workspace is implemented as a React/MUI feature slice under `frontend/src/engineering`. It consumes existing REST APIs only and performs no engineering calculations. API values such as power, air, water, area, lifecycle, and replacement value are normalized for display exactly as received.

## Component Hierarchy

- `EngineeringPage`
- `EngineeringWorkspaceProvider`
- `EngineeringToolbar`
- `EngineeringTree`
- `EngineeringGrid`
- `DetailsPanel`
- `SvgViewerPlaceholder`

## API Usage

The service `frontend/src/engineering/services/engineeringApi.ts` calls:

- `GET /api/buildings`
- `GET /api/departments`
- `GET /api/equipment`

The workspace does not read repository JSON files directly and does not call analytics, KPI, PMDB, repository, or calculation engines.

## Folder Structure

- `components/`: tree, grid, details, and SVG placeholder UI
- `context/`: workspace state, selection, loading, error, and refresh handling
- `services/`: REST API adapter
- `types/`: shared engineering workspace TypeScript types
- `__tests__/`: dependency-free contract tests

## Future SVG Integration Point

`SvgViewerPlaceholder` reserves the Factory Layout area and displays `SVG Viewer Coming Soon`. Future SVG rendering should replace only this placeholder component and continue to consume data through REST APIs or a future approved SVG endpoint.

## Notes

- AG Grid is configured read-only with sorting, filtering, pagination, column resizing, column reordering, quick search, and row selection.
- The top toolbar coordinates global search, refresh, CSV export, tree collapse, tree expand, and breadcrumb navigation through workspace context.
- Loading, timeout, API failure, no-data, and unexpected-error states are handled in the context and surfaced in the workspace UI.
- Tree behavior is expand/collapse capable, icon-based, searchable, selection-aware, and structured for future lazy loading.
