# Portal-001 Architecture Diagram

```text
Frozen BusPy Engineering Backend
PMDB / Analytics / KPI / Factory Intelligence
                |
                | REST APIs / generated JSON
                v
        Portal-001 Backend
        FastAPI + Pydantic
        Auth placeholder
        Service placeholders
                |
                | JSON API
                v
        Portal-001 Frontend
        React + TypeScript
        Material UI
        React Router
        AG Grid
        Chart.js
```

## Boundary

Portal-001 is a presentation and orchestration layer only. It contains no engineering calculations and does not alter the frozen architecture.
