# Portal-001 Developer Guide

## Backend Layout

- `backend/app/main.py`: FastAPI application factory.
- `backend/app/api`: API routers.
- `backend/app/auth`: JWT placeholder.
- `backend/app/config`: Pydantic settings.
- `backend/app/middleware`: error handling.
- `backend/app/services`: placeholder service classes.
- `backend/app/schemas`: Pydantic response models.

## Frontend Layout

- `frontend/src/layouts`: portal frame, sidebar, top navigation.
- `frontend/src/pages`: routed pages.
- `frontend/src/services`: mock service classes.
- `frontend/src/hooks`: React data hooks.
- `frontend/src/theme`: Material UI theme.
- `frontend/src/types`: TypeScript contracts.

## Development Rules

- Do not import analytics engines into portal UI components.
- Do not read or mutate PMDB source data from the frontend.
- Do not duplicate electrical, air, water, space, CAPEX, lifecycle, KPI, or Factory Intelligence calculations.
- API integration should consume stable REST endpoints or already generated JSON.
- Authentication currently uses a placeholder and must be replaced before production identity rollout.
