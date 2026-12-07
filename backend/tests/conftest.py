from collections.abc import AsyncIterator

import asyncpg
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

import app.models  # noqa: F401  registers all models on Base.metadata
from app.core.config import settings
from app.core.db import Base, get_session
from app.main import app

TEST_DB_URL = make_url(settings.database_url).set(database="softjol_test")


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(scope="session")
async def _test_database() -> None:
    """Create the test database once if it does not exist."""
    url = TEST_DB_URL.set(drivername="postgresql", database="postgres")
    conn = await asyncpg.connect(url.render_as_string(hide_password=False))
    try:
        exists = await conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1", TEST_DB_URL.database
        )
        if not exists:
            await conn.execute(f'CREATE DATABASE "{TEST_DB_URL.database}"')
    finally:
        await conn.close()


@pytest.fixture
async def client(_test_database: None) -> AsyncIterator[AsyncClient]:
    """An API client backed by a freshly reset test database."""
    engine = create_async_engine(TEST_DB_URL, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    sessions = async_sessionmaker(engine, expire_on_commit=False)

    async def override_session():
        async with sessions() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()
    await engine.dispose()
