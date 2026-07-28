# Portal-001 Installation Guide

## Backend

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn app.main:create_app --factory --reload --app-dir backend
```

Backend URL:

- `http://localhost:8000/api/v1/health`
- `http://localhost:8000/api/v1/docs`

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

- `http://localhost:5173`

## Notes

- The frontend uses mock data only.
- The backend services are placeholders.
- No portal component performs engineering calculations.
