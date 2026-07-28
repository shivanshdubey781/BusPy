# BusPy Codebase Architecture Guide

## Purpose of this document

This document explains what this repository actually does, which parts are active today, what each important file is responsible for, and how the frontend talks to the backend.

It is written from a software-architecture point of view so you can quickly answer:

- What is this project?
- Which folders matter at runtime?
- Which backend files serve which frontend pages?
- Which files are part of the old engineering platform and which are part of the newer portal?

This guide focuses on first-party source code. It intentionally does **not** document generated or vendor folders like `frontend/node_modules`, `frontend/dist`, `__pycache__`, or cache folders.

---

## 1. What this repository is

This repository contains **two connected layers**:

1. **A legacy/frozen engineering platform**
   - Generates plant layout drawings, analytics, reports, and exported artifacts.
   - Produces files such as `output/ga001.svg`, `output/ga001.metadata.json`, KPI JSON files, and engineering reports.

2. **A newer portal application**
   - Backend: FastAPI service under `backend/app`
   - Frontend: React + TypeScript portal under `frontend/src`
   - Purpose: visualize, browse, and export already-generated engineering data

In simple words:

- The **engineering platform creates the data and drawing outputs**
- The **portal reads those outputs and presents them in a browser**

This is why many backend endpoints do not perform deep calculations themselves. They mainly expose frozen/generated JSON, SVG, and metadata to the frontend.

---

## 2. High-level runtime architecture

### Main system flow

```text
Repository JSON + PDP deliverables + output SVG/metadata
        ->
Legacy engineering engines generate analytics and layout files
        ->
FastAPI backend reads those files through repository classes
        ->
React frontend fetches API responses
        ->
Pages render dashboards, engineering hierarchy, utilities, assets, reports
```

### Current active app flow

```text
Browser
  -> frontend/src/services/*.ts
  -> FastAPI endpoints in backend/app/api/*.py
  -> backend/app/services/*.py
  -> backend/app/repositories/*.py
  -> JSON/SVG files inside PDP/, output/, and repository/
```

---

## 3. Which folders matter most

### Active portal application

- `frontend/`
  - React portal UI
- `backend/`
  - FastAPI API layer for the portal

### Engineering platform / data generation

- `application/`
  - top-level orchestration of the engineering pipeline
- `core/`
  - analytics, validation, reporting, rendering orchestration
- `engine/`
  - drawing/rendering engines and lower-level drawing utilities
- `layout/`
  - layout logic such as machine placement
- `models/`
  - domain models like building, department, machine, plot
- `repository/`
  - loads project/building/machine/process/placement source data
- `optimization/`
  - optimization logic
- `renderers/` and `engine/renderers/`
  - render visual engineering outputs
- `exporters/`
  - export final files such as SVG

### Data / deliverables

- `PDP/`
  - project deliverables, KPI JSON, equipment master, reports
- `output/`
  - generated artifacts like `ga001.svg` and metadata
- `config/`
  - settings and styles for the engineering platform
- `docs/`
  - design, architecture, release, and package documentation
- `tests/`
  - backend/API/SVG validation tests

---

## 4. The most important entry points

### Engineering platform entry point

- `build.py`
  - starts the legacy engineering pipeline
  - creates a `DrawingPipeline` and runs it

### Portal backend entry point

- `backend/app/main.py`
  - creates the FastAPI app
  - configures CORS, logging, error handlers
  - mounts all API routers

### Portal frontend entry point

- `frontend/src/main.tsx`
  - boots the React app
  - applies MUI theme
  - enables routing

---

## 5. Backend architecture

The backend follows a clean layered structure:

```text
API Router -> Service -> Repository -> JSON/SVG files
```

### 5.1 Backend app bootstrap

- `backend/app/main.py`
  - main FastAPI factory
  - includes all routers through `api_router`
  - exposes docs at `/api/docs`

- `backend/app/config/settings.py`
  - central runtime settings
  - defines app name, version, API prefix, CORS origins, JWT defaults

- `backend/app/utils/logging.py`
  - logging configuration

- `backend/app/middleware/error_handler.py`
  - shared API error handling registration

### 5.2 API routing layer

- `backend/app/api/router.py`
  - central router aggregator
  - wires health, version, dashboard, engineering, layout, utilities, reports

- `backend/app/api/dashboard.py`
  - endpoints:
    - `GET /api/dashboard`
    - `GET /api/dashboard/health`
    - `GET /api/dashboard/risks`
    - `GET /api/dashboard/opportunities`
    - `GET /api/kpi`

- `backend/app/api/engineering.py`
  - endpoints:
    - `GET /api/buildings`
    - `GET /api/departments`
    - `GET /api/equipment`

- `backend/app/api/utilities.py`
  - endpoints:
    - `GET /api/electrical`
    - `GET /api/air`
    - `GET /api/water`
    - `GET /api/space`
    - `GET /api/capex`
    - `GET /api/lifecycle`

- `backend/app/api/layout.py`
  - endpoints:
    - `GET /api/layout`
    - `GET /api/layout/metadata`
    - `GET /api/layout/metadata/validation`
  - serves the SVG layout and its metadata

- `backend/app/api/v1/health.py`
  - `GET /api/v1/health`

- `backend/app/api/v1/version.py`
  - `GET /api/v1/version`

- `backend/app/api/v1/dashboard.py`
  - `GET /api/v1/dashboard/summary`

- `backend/app/api/v1/reports.py`
  - report listing, content view, PDF, CSV

- `backend/app/api/reports.py`
  - simply re-exports the v1 reports router

### 5.3 Service layer

These files contain backend business logic and response shaping.

- `backend/app/services/dashboard_service.py`
  - reads dashboard dataset
  - extracts full dashboard payload, KPI payload, health, risks, opportunities
  - computes status labels like `Healthy`, `Watch`, `Critical`

- `backend/app/services/engineering_service.py`
  - serves building, department, and equipment data
  - prefers `output/ga001.metadata.json` when available
  - falls back to dashboard/equipment JSON when needed
  - normalizes engineering information for the engineering workspace

- `backend/app/services/utility_service.py`
  - exposes electrical, air, water, space, capex, lifecycle summaries
  - mostly passes through frozen JSON payloads

- `backend/app/services/report_service.py`
  - lists available reports from dashboard metadata
  - resolves report paths across multiple PDP directories
  - returns raw report content
  - converts report data into downloadable CSV or PDF

### 5.4 Repository layer

These files are the backend's file readers.

- `backend/app/repositories/base.py`
  - generic JSON file loader
  - shared error handling for missing/invalid JSON

- `backend/app/repositories/dashboard_repository.py`
  - reads:
    - `PDP/Package-2/ICVMSP/05_ECR/kpi/dashboard_dataset.json`
    - `PDP/Package-2/ICVMSP/05_ECR/kpi/engineering_kpi.json`

- `backend/app/repositories/engineering_repository.py`
  - reads:
    - dashboard dataset
    - `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`
    - `output/ga001.metadata.json`

- `backend/app/repositories/utility_repository.py`
  - reads utility summary JSON files under `PDP/Package-2/ICVMSP/05_ECR/...`

- `backend/app/repositories/report_repository.py`
  - currently reads dashboard dataset to discover output files

### 5.5 Schema layer

- `backend/app/schemas/dashboard.py`
  - response schema wrappers for dashboard, engineering, utilities

- `backend/app/schemas/report.py`
  - report list and report content schemas

- `backend/app/schemas/health.py`
  - health response model

- `backend/app/schemas/version.py`
  - version response model

### 5.6 SVG metadata layer

This is important because the engineering page uses both the SVG drawing and JSON metadata.

- `backend/app/svg/metadata_loader.py`
  - ensures metadata exists
  - loads and validates `output/ga001.metadata.json`
  - generates metadata when missing

- `backend/app/svg/metadata_generator.py`
  - builds metadata from dashboard data and equipment master
  - creates building, department, and equipment metadata objects

- `backend/app/svg/svg_mapper.py`
  - helper functions for stable IDs and SVG-safe IDs

- `backend/app/svg/metadata_models.py`
  - Pydantic models for metadata documents

- `backend/app/svg/metadata_validator.py`
  - validates metadata against the SVG

- `backend/app/svg/svg_mapper.py`
  - maps record values into usable SVG identifiers

### 5.7 Authentication placeholders

- `backend/app/auth/jwt.py`
  - JWT helper area
  - looks preparatory rather than deeply integrated today

---

## 6. Frontend architecture

The frontend uses a common React pattern:

```text
Page -> Hook -> Service -> Backend API
```

### 6.1 App shell

- `frontend/src/main.tsx`
  - React bootstrap

- `frontend/src/routes/AppRoutes.tsx`
  - defines page routes

- `frontend/src/layouts/PortalLayout.tsx`
  - main portal shell
  - top app bar + permanent side navigation + routed content area

- `frontend/src/theme/theme.ts`
  - shared MUI theme

- `frontend/src/styles.css`
  - global styling

### 6.2 Pages

- `frontend/src/pages/DashboardPage.tsx`
  - executive KPI dashboard
  - charts, summary cards, risks, opportunities

- `frontend/src/pages/EngineeringPage.tsx`
  - engineering workspace
  - combines hierarchy tree, SVG/3D viewer, and details panel

- `frontend/src/pages/UtilitiesPage.tsx`
  - utility analytics tabs for electrical, air, water, space

- `frontend/src/pages/AssetsPage.tsx`
  - capex and lifecycle analytics

- `frontend/src/pages/ReportsPage.tsx`
  - report browser, preview, PDF/CSV download

- `frontend/src/pages/AdministrationPage.tsx`
  - placeholder page for future auth/settings features

### 6.3 Hooks

- `frontend/src/hooks/useDashboardDataset.ts`
  - loads dashboard data for `DashboardPage`

- `frontend/src/hooks/useUtilitiesData.ts`
  - loads electrical, air, water, and space together

- `frontend/src/hooks/useAssetsData.ts`
  - loads capex and lifecycle together

- `frontend/src/hooks/useReportsData.ts`
  - loads report list

- `frontend/src/hooks/usePortalSummary.ts`
  - present in repo, likely for future/alternative summary usage

### 6.4 Services

- `frontend/src/services/dashboardDatasetService.ts`
  - fetches `/api/dashboard`

- `frontend/src/services/utilityService.ts`
  - fetches:
    - `/api/electrical`
    - `/api/air`
    - `/api/water`
    - `/api/space`

- `frontend/src/services/assetService.ts`
  - fetches:
    - `/api/capex`
    - `/api/lifecycle`

- `frontend/src/services/reportService.ts`
  - fetches reports
  - loads report content
  - triggers PDF/CSV downloads
  - includes fallback handling for `/api/v1/reports`

- `frontend/src/services/mockPortalService.ts`
  - mock service support area

### 6.5 Dashboard types

- `frontend/src/types/dashboard.ts`
  - dashboard payload typing

- `frontend/src/types/kpi.ts`
  - KPI typing support

### 6.6 Engineering workspace module

This is the richest frontend feature and deserves special attention.

#### Context / state

- `frontend/src/engineering/context/EngineeringWorkspaceContext.tsx`
  - central state manager for engineering workspace
  - loads buildings, departments, equipment
  - builds tree hierarchy
  - tracks selected item, search, expand/collapse, refresh, export

#### API and metadata services

- `frontend/src/engineering/services/engineeringApi.ts`
  - fetches engineering data from:
    - `/api/buildings`
    - `/api/departments`
    - `/api/equipment`
  - normalizes different backend field names into a consistent frontend record

- `frontend/src/engineering/services/layoutApi.ts`
  - fetches `/api/layout` SVG

- `frontend/src/engineering/metadata/metadataService.ts`
  - fetches `/api/layout/metadata`

- `frontend/src/engineering/metadata/metadataTypes.ts`
  - TypeScript contracts for layout metadata

#### Visual components

- `frontend/src/engineering/components/EngineeringTree.tsx`
  - hierarchical browser:
    - site
    - building
    - department
    - equipment

- `frontend/src/engineering/components/FactoryLayoutViewer.tsx`
  - interactive layout viewer
  - supports:
    - SVG 2D view
    - 3D view toggle
    - zoom/pan
    - layer visibility
    - search
    - select object from SVG
    - export SVG/PNG
  - maps selected SVG elements back into engineering records

- `frontend/src/engineering/components/FactoryLayout3DViewer.tsx`
  - 3D visualization surface
  - used by `FactoryLayoutViewer`

- `frontend/src/engineering/components/DetailsPanel.tsx`
  - shows details of selected building/department/equipment

- `frontend/src/engineering/components/EngineeringGrid.tsx`
  - ag-Grid tabular engineering data view
  - supports CSV export
  - mainly complements tree/detail interactions

#### Engineering types and tests

- `frontend/src/engineering/types/engineering.ts`
  - shared engineering record types

- `frontend/src/engineering/__tests__/eng-001.contract.test.mjs`
  - contract test for engineering frontend behavior

---

## 7. Exact frontend-backend relationships

This is the most important practical mapping.

### Dashboard page

- Frontend page:
  - `frontend/src/pages/DashboardPage.tsx`
- Hook:
  - `frontend/src/hooks/useDashboardDataset.ts`
- Service:
  - `frontend/src/services/dashboardDatasetService.ts`
- Backend endpoint:
  - `GET /api/dashboard`
- Backend flow:
  - `backend/app/api/dashboard.py`
  - `backend/app/services/dashboard_service.py`
  - `backend/app/repositories/dashboard_repository.py`
  - `PDP/.../dashboard_dataset.json`

### Utilities page

- Frontend page:
  - `frontend/src/pages/UtilitiesPage.tsx`
- Hook:
  - `frontend/src/hooks/useUtilitiesData.ts`
- Service:
  - `frontend/src/services/utilityService.ts`
- Backend endpoints:
  - `GET /api/electrical`
  - `GET /api/air`
  - `GET /api/water`
  - `GET /api/space`
- Backend flow:
  - `backend/app/api/utilities.py`
  - `backend/app/services/utility_service.py`
  - `backend/app/repositories/utility_repository.py`
  - PDP utility summary JSON files

### Assets page

- Frontend page:
  - `frontend/src/pages/AssetsPage.tsx`
- Hook:
  - `frontend/src/hooks/useAssetsData.ts`
- Service:
  - `frontend/src/services/assetService.ts`
- Backend endpoints:
  - `GET /api/capex`
  - `GET /api/lifecycle`
- Backend flow:
  - `backend/app/api/utilities.py`
  - `backend/app/services/utility_service.py`
  - `backend/app/repositories/utility_repository.py`
  - PDP capex/lifecycle JSON files

### Reports page

- Frontend page:
  - `frontend/src/pages/ReportsPage.tsx`
- Hook:
  - `frontend/src/hooks/useReportsData.ts`
- Service:
  - `frontend/src/services/reportService.ts`
- Backend endpoints:
  - `GET /api/reports`
  - `GET /api/reports/content`
  - `GET /api/reports/pdf`
  - `GET /api/reports/csv`
  - fallback to `/api/v1/reports...`
- Backend flow:
  - `backend/app/api/v1/reports.py`
  - `backend/app/services/report_service.py`
  - `backend/app/repositories/report_repository.py`
  - dashboard metadata + PDP report files

### Engineering page

- Frontend page:
  - `frontend/src/pages/EngineeringPage.tsx`
- Context:
  - `frontend/src/engineering/context/EngineeringWorkspaceContext.tsx`
- Services:
  - `frontend/src/engineering/services/engineeringApi.ts`
  - `frontend/src/engineering/services/layoutApi.ts`
  - `frontend/src/engineering/metadata/metadataService.ts`
- Backend endpoints:
  - `GET /api/buildings`
  - `GET /api/departments`
  - `GET /api/equipment`
  - `GET /api/layout`
  - `GET /api/layout/metadata`
  - `GET /api/layout/metadata/validation`
- Backend flow:
  - engineering APIs -> `backend/app/services/engineering_service.py`
  - layout APIs -> `backend/app/api/layout.py` + `backend/app/svg/*`
  - data sources -> `output/ga001.svg`, `output/ga001.metadata.json`, dashboard JSON, equipment master

---

## 8. How the engineering page really works

The engineering workspace combines **three independent data sources**:

1. **Building/department/equipment API payloads**
   - provide structured records for tree, details panel, and grid

2. **SVG layout**
   - provides the visible plant drawing

3. **Layout metadata JSON**
   - links SVG element IDs back to engineering entities

### Selection flow

```text
User clicks tree item
  -> selected engineering record updates
  -> viewer highlights matching SVG object

User clicks SVG object
  -> metadata is read from SVG attributes or metadata JSON
  -> matching engineering record is selected
  -> details panel updates
```

This bidirectional linking is the most architecturally interesting part of the portal.

---

## 9. Legacy engineering platform structure

The portal is only one part of the repository. A large amount of code belongs to the older engineering platform that generates the files consumed by the portal.

### 9.1 Application orchestration

- `application/drawing_pipeline.py`
  - master orchestration class for the legacy platform
  - loads configuration and repository data
  - runs validation, process, placement, flow, analysis, optimization, dashboard, rendering, export, and report engines
  - ultimately generates layout/output artifacts

- `build.py`
  - simple command-line entry point for the pipeline

### 9.2 Core engines

Representative important files:

- `core/engine_manager.py`
  - executes the registered engines in order

- `core/process_engine.py`
  - process-step logic

- `core/placement_engine.py`
  - placement-rule application

- `core/flow_engine.py`
  - flow relationships/routing analysis

- `core/optimization_engine.py`
  - optimization coordinator

- `core/executive_dashboard_engine.py`
  - produces executive analytics used by the portal dashboard layer

- `core/report_engine.py`
  - generates report outputs

- `core/excel_export_engine.py`
  - exports engineering data to Excel outputs

- `core/pdf_report_engine.py`
  - exports PDF deliverables

- `core/validation_engine.py`
  - validates upstream data before analysis/rendering

### 9.3 Analysis engines

- `core/analysis/capacity_engine.py`
- `core/analysis/cost_engine.py`
- `core/analysis/distance_engine.py`
- `core/analysis/travel_engine.py`
- `core/analysis/utilization_engine.py`

These appear to calculate the analytics that later become utility, cost, lifecycle, and dashboard summaries.

### 9.4 Engine and rendering infrastructure

- `engine/`
  - foundational drawing engine utilities
  - canvas, geometry, layer, repository access, smart drawing helpers

- `core/rendering/`
  - rendering coordination for buildings, flows, machines, roads, parking

- `engine/renderers/` and `renderers/`
  - detailed drawing/rendering components

### 9.5 Repository and domain models

- `repository/`
  - engineering-source data loader layer
  - includes project, plot, building, department, logistics, utility, machine, placement, process, and flow data

- `models/`
  - domain entities such as:
    - `building.py`
    - `department.py`
    - `machine.py`
    - `plot.py`
    - `road.py`
    - `parking.py`
    - `utility.py`
    - `process_step.py`
    - analysis result models under `models/analysis`

### 9.6 Optimization

- `optimization/`
  - capacity, layout, process, travel, utility, expansion, and scoring optimizers

### 9.7 Why this matters to the portal

The portal backend does not invent most plant data. It **depends on files produced or curated by this engineering platform**, especially:

- dashboard KPI JSON
- utility summary JSON
- equipment master JSON
- layout SVG
- layout metadata JSON
- reports and deliverables

---

## 10. Important data files

### Portal-facing data sources

- `PDP/Package-2/ICVMSP/05_ECR/kpi/dashboard_dataset.json`
  - main dashboard dataset

- `PDP/Package-2/ICVMSP/05_ECR/kpi/engineering_kpi.json`
  - engineering KPI payload

- `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`
  - source equipment records

- `output/ga001.svg`
  - factory layout SVG served to the frontend

- `output/ga001.metadata.json`
  - metadata mapping for the SVG

### Supporting engineering input data

- `repository/*.json`
  - project, plot, roads, buildings, departments, logistics, machines, parking, utilities

- `repository/data/*.json`
  - flow, process, machine, and placement rule data

---

## 11. Tests and what they validate

- `tests/api_001_api_test.py`
  - validates backend endpoints respond successfully
  - checks dashboard and health behavior
  - checks OpenAPI exposure

- `tests/api_001_service_test.py`
  - service-layer tests for dashboard and engineering logic

- `tests/api_001_repository_test.py`
  - repository layer tests

- `tests/portal_backend_test.py`
  - checks `/api/v1/health`

- `tests/svg_002_metadata_test.py`
  - likely validates SVG metadata behavior and structure

- `frontend/src/engineering/__tests__/eng-001.contract.test.mjs`
  - frontend engineering contract test

---

## 12. Build and run understanding

### Frontend

- stack:
  - React 18
  - TypeScript
  - Vite
  - MUI
  - ag-Grid
  - Chart.js
  - Three.js

- main file:
  - `frontend/package.json`

### Backend

- stack:
  - FastAPI
  - Pydantic v2
  - Uvicorn

- dependency file:
  - `backend/requirements.txt`

### Legacy engineering platform

- entry:
  - `python build.py`

This likely regenerates the drawing/report artifacts that the portal later consumes.

---

## 13. Architectural observations

### Strengths

- Clear backend layering: router -> service -> repository
- Frontend follows predictable page -> hook -> service pattern
- Engineering workspace has a strong metadata-based selection model
- Portal is decoupled from heavy engineering computation by reading frozen/generated outputs

### Important practical reality

This is **not** a pure single-app repository. It is a **hybrid repository** containing:

- a production-style portal application
- a larger frozen engineering generation platform
- project deliverables and output artifacts

So when reading the code, always ask:

- Is this file part of the portal UI/API?
- Is this file part of the engineering generation pipeline?
- Or is it a generated data/deliverable file consumed by the portal?

### Main coupling point

The portal's biggest dependency is on file-based data contracts:

- JSON summary structure
- report file names/paths
- SVG IDs and metadata IDs

If those data contracts change, both backend and frontend can break even if no UI code changes.

---

## 14. Recommended mental model for understanding this repo

Use this order when learning the project:

1. Start with `frontend/src/routes/AppRoutes.tsx`
2. Read each page in `frontend/src/pages`
3. For a page, trace its hook and service
4. Follow the service to the matching backend API file
5. Follow the API file to its service and repository
6. Identify which JSON/SVG file is the true data source
7. Only then go into the legacy `application/core/engine/repository` layers if you need to understand how the data was originally generated

---

## 15. Short file-role summary

If you want the shortest possible map:

- `build.py`
  - runs the old engineering generator

- `application/drawing_pipeline.py`
  - orchestrates the old full engineering pipeline

- `backend/app/main.py`
  - starts the FastAPI portal backend

- `backend/app/api/*.py`
  - defines API endpoints

- `backend/app/services/*.py`
  - shapes business/API logic

- `backend/app/repositories/*.py`
  - reads JSON files

- `backend/app/svg/*.py`
  - connects SVG drawing with metadata

- `frontend/src/main.tsx`
  - starts the React app

- `frontend/src/routes/AppRoutes.tsx`
  - routing map

- `frontend/src/pages/*.tsx`
  - feature pages

- `frontend/src/hooks/*.ts`
  - async page data loading

- `frontend/src/services/*.ts`
  - frontend API clients

- `frontend/src/engineering/*`
  - advanced engineering workspace module

- `PDP/` and `output/`
  - the real data consumed by the portal

---

## 16. Final conclusion

The current application is best understood as a **portal on top of a frozen engineering platform**.

- The **legacy platform** generates layout drawings, KPIs, utility summaries, reports, and metadata.
- The **backend** exposes those artifacts through a structured API.
- The **frontend** renders them into dashboard, engineering, utilities, assets, and reports experiences.

If your goal is to understand what any file does, first classify it into one of these buckets:

1. portal frontend
2. portal backend
3. engineering pipeline
4. input/output data
5. documentation/tests

That one classification step makes the whole repository much easier to read.
