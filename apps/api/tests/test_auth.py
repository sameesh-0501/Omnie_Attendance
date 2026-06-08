from fastapi.testclient import TestClient

from core.config import config
from main import app


def test_auth_requires_authentication() -> None:
    settings = config()
    client = TestClient(app)

    if settings.is_microsoft_auth_enabled:
        response = client.get("/auth/me")
    else:
        response = client.post(
            "/auth/login",
            json={"email": "invalid@example.com", "password": "badpass12"},
        )

    assert response.status_code == 401


def test_basic_login_returns_access_token() -> None:
    settings = config()
    client = TestClient(app)

    if settings.is_microsoft_auth_enabled:
        return

    response = client.post(
        "/auth/login",
        json={
            "email": settings.admin_email,
            "password": settings.admin_password,
        },
    )

    assert response.status_code == 200

    payload = response.json()
    assert payload["user"]["email"] == settings.admin_email
    assert payload["token_type"] == "bearer"
    assert isinstance(payload["access_token"], str)
    assert payload["access_token"]


def test_basic_protected_route_requires_token() -> None:
    settings = config()
    client = TestClient(app)

    if settings.is_microsoft_auth_enabled:
        return

    response = client.get("/dashboard/summary")

    assert response.status_code == 401
