.PHONY: install-backend test-backend run-backend migrate

install-backend:
	cd backend && uv pip install --python .venv/Scripts/python.exe -e ".[dev]"

test-backend:
	cd backend && .venv/Scripts/python.exe -m pytest -v -m "not live"

run-backend:
	cd backend && .venv/Scripts/python.exe -m uvicorn app.main:app --reload

migrate:
	cd backend && .venv/Scripts/python.exe -m alembic upgrade head
