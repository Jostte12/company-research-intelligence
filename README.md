# Company Research Intelligence

CRI is a modular FastAPI and React application for authorized company research, reputation analysis, AI-assisted summaries, Excel export, and Google Sheets synchronization.

**Status:** active MVP development on `feat/mvp-implementation`. Credential-gated integrations are not operational until their documented live tests pass.

## Development requirements

- Python 3.12
- Node.js 22+
- Git

## Backend quick start

```powershell
cd backend
uv venv --python 3.12 .venv
uv pip install --python .venv/Scripts/python.exe -e ".[dev]"
Copy-Item ../.env.example .env
.venv/Scripts/python.exe -m alembic upgrade head
.venv/Scripts/python.exe -m uvicorn app.main:app --reload
```

Run backend checks:

```powershell
.venv/Scripts/python.exe -m pytest -v
```

API documentation is available at `http://localhost:8000/docs`; the health endpoint is `http://localhost:8000/api/v1/health`.

Frontend, connector, AI, Google Sheets, and REA instructions are added with their verified implementations. See `docs/superpowers/specs/2026-12-17-cri-architecture-design.md` for the architecture baseline.
