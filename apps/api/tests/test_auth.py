from fastapi.testclient import TestClient

from core.settings import get_settings
from main import app


def test_auth_requires_authentication() -> None:
    settings = get_settings()
    client = TestClient(app)

    if settings.is_microsoft_auth_enabled:
        response = client.get("/auth/me")
    else:
        response = client.post(
            "/auth/login",
            json={"email": "invalid@example.com", "password": "badpass12"},
        )

    assert response.status_code == 401
