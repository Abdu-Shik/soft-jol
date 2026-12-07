# backend

FastAPI + SQLAlchemy 2 (async) + Alembic.

```sh
uv sync
cp .env.example .env
uv run fastapi dev app/main.py   # http://localhost:8000/docs
uv run pytest
uv run alembic revision --autogenerate -m "message"
uv run alembic upgrade head
```
