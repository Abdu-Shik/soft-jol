import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.anyio

USER = {"email": "Aida@Example.com", "password": "correct-horse", "full_name": "Aida"}


async def register(client: AsyncClient, **overrides) -> dict:
    response = await client.post("/auth/register", json={**USER, **overrides})
    assert response.status_code == 201, response.text
    return response.json()


async def login(client: AsyncClient, email: str = USER["email"], password: str = USER["password"]):
    return await client.post("/auth/login", json={"email": email, "password": password})


async def test_register_returns_user_without_password(client: AsyncClient) -> None:
    user = await register(client)
    assert user["email"] == "aida@example.com"
    assert user["role"] == "tourist"
    assert "password" not in user and "password_hash" not in user


async def test_register_duplicate_email_case_insensitive(client: AsyncClient) -> None:
    await register(client)
    response = await client.post("/auth/register", json={**USER, "email": "aida@EXAMPLE.com"})
    assert response.status_code == 409


async def test_register_as_supplier(client: AsyncClient) -> None:
    user = await register(client, role="supplier")
    assert user["role"] == "supplier"


async def test_register_as_admin_is_rejected(client: AsyncClient) -> None:
    response = await client.post("/auth/register", json={**USER, "role": "admin"})
    assert response.status_code == 422


async def test_register_short_password_is_rejected(client: AsyncClient) -> None:
    response = await client.post("/auth/register", json={**USER, "password": "short"})
    assert response.status_code == 422


async def test_login_and_me(client: AsyncClient) -> None:
    await register(client)
    response = await login(client)
    assert response.status_code == 200
    tokens = response.json()

    me = await client.get("/users/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == "aida@example.com"


async def test_login_wrong_password(client: AsyncClient) -> None:
    await register(client)
    response = await login(client, password="wrong-password")
    assert response.status_code == 401


async def test_login_unknown_email(client: AsyncClient) -> None:
    response = await login(client, email="nobody@example.com")
    assert response.status_code == 401


async def test_me_requires_token(client: AsyncClient) -> None:
    assert (await client.get("/users/me")).status_code == 401
    bad = await client.get("/users/me", headers={"Authorization": "Bearer not-a-token"})
    assert bad.status_code == 401


async def test_refresh_issues_new_tokens(client: AsyncClient) -> None:
    await register(client)
    tokens = (await login(client)).json()

    response = await client.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert response.status_code == 200
    new_access = response.json()["access_token"]
    me = await client.get("/users/me", headers={"Authorization": f"Bearer {new_access}"})
    assert me.status_code == 200


async def test_token_types_are_not_interchangeable(client: AsyncClient) -> None:
    await register(client)
    tokens = (await login(client)).json()

    as_access = await client.get(
        "/users/me", headers={"Authorization": f"Bearer {tokens['refresh_token']}"}
    )
    assert as_access.status_code == 401
    as_refresh = await client.post("/auth/refresh", json={"refresh_token": tokens["access_token"]})
    assert as_refresh.status_code == 401
