# backend

FastAPI + SQLAlchemy 2 (async) + Alembic.

Run API and Postgres in Docker (migrations apply on start):

```sh
docker compose up -d --build   # from repo root; API at http://localhost:8000/docs
```

Or run the API locally against the Postgres container:

```sh
docker compose up -d db          # from repo root
uv sync
cp .env.example .env
uv run fastapi dev app/main.py   # http://localhost:8000/docs
uv run pytest
uv run alembic revision --autogenerate -m "message"
uv run alembic upgrade head
```
