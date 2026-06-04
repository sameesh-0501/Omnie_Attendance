from fastapi.testclient import TestClient

from main import app


def test_login_rejects_invalid_credentials() -> None:
    client = TestClient(app)

    response = client.post("/auth/login", json={"email": "invalid@example.com", "password": "badpass12"})

    assert response.status_code == 401
