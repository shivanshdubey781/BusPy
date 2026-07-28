# API-001 REST API Layer & Repository Pattern

## Architecture

Architecture version remains `1.3.0 (FROZEN)`.

The portal data path is:

`React Portal -> REST API -> Service -> Repository -> JSON Files -> Frozen Engineering Backend`

The portal must not read analytics JSON files directly. JSON payloads are exposed through FastAPI endpoints and remain unchanged.

## Repository Pattern

Repositories only read JSON files, validate existence, and return parsed objects. They do not calculate, modify, filter, or generate analytics.

Services handle response validation, existing-value selection, formatting for API-specific responses, and HTTP error mapping. They do not perform engineering calculations or mutate KPI values.

## Folder Structure

```text
backend/app/repositories/
  dashboard_repository.py
  engineering_repository.py
  utility_repository.py
  report_repository.py

backend/app/services/
  dashboard_service.py
  engineering_service.py
  utility_service.py
  report_service.py

backend/app/api/
  dashboard.py
  engineering.py
  utilities.py
  reports.py
```

## API List

| Method | Endpoint | Response |
| --- | --- | --- |
| GET | `/api/dashboard` | `dashboard_dataset.json` |
| GET | `/api/dashboard/health` | Factory Health and Factory Status |
| GET | `/api/dashboard/risks` | Top Risks |
| GET | `/api/dashboard/opportunities` | Top Opportunities |
| GET | `/api/kpi` | `engineering_kpi.json` |
| GET | `/api/buildings` | Building Summary |
| GET | `/api/departments` | Department Summary |
| GET | `/api/equipment` | Equipment Summary |
| GET | `/api/electrical` | Electrical Summary |
| GET | `/api/air` | Air Summary |
| GET | `/api/water` | Water Summary |
| GET | `/api/space` | Space Summary |
| GET | `/api/capex` | CAPEX Summary |
| GET | `/api/lifecycle` | Lifecycle Summary |

Swagger is available at `/api/docs`.

## Example Requests

```bash
curl http://127.0.0.1:8000/api/dashboard
curl http://127.0.0.1:8000/api/dashboard/health
curl http://127.0.0.1:8000/api/electrical
```

## Example Responses

`GET /api/dashboard/health`

```json
{
  "factory_health": 84.96,
  "factory_status": "Healthy"
}
```

`GET /api/dashboard/risks`

```json
[
  {
    "risk": "Installation year data unavailable",
    "severity": "Low"
  }
]
```

## Error Handling

Missing JSON returns `404`.

Invalid request or invalid JSON shape returns `400`.

Unexpected errors return `500`.

Logs include API requests, repository reads, validation failures, missing JSON, and unhandled exceptions.
