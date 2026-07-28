# Portal-001 BusPy Enterprise Portal

Portal-001 is the enterprise web portal layer for BusPy.

The portal is intentionally separated from the frozen engineering backend. It consumes REST APIs and generated JSON outputs, and it never performs engineering calculations, analytics, or PMDB mutations.

## Scope

- FastAPI backend skeleton
- React TypeScript frontend skeleton
- Material UI layout
- React Router navigation
- AG Grid report table placeholder
- Chart.js dashboard placeholder
- JWT authentication placeholder
- Production-ready folder structure

## Frozen Backend Boundary

The following modules are not modified by Portal-001:

- PMDB
- Common Engineering Analytics Framework
- Electrical, Air, Water, Space, CAPEX, Lifecycle analytics
- KPI Engine
- Factory Intelligence

Architecture remains `1.3.0 FROZEN`.
