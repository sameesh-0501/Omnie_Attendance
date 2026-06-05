from fastapi.testclient import TestClient

from main import app


def test_auth_me_requires_bearer_token() -> None:
    client = TestClient(app)

    response = client.get("/auth/me")

    assert response.status_code == 401
