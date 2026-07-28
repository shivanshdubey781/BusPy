# BusPy Enterprise Portal Backend

FastAPI backend skeleton for Portal-001.

This service exposes portal APIs only. It does not perform engineering calculations and does not modify the frozen BusPy Engineering Platform backend.

## Run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn app.main:create_app --factory --reload --app-dir backend
```

## Endpoints

- `GET /api/v1/health`
- `GET /api/v1/version`
- `GET /api/v1/dashboard/summary`
- `GET /api/v1/reports`
