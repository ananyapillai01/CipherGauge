
from fastapi.testclient import TestClient

from app.main import app
from app.services.breach_checker import BreachCheckError

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "operational"


def test_analyze_endpoint():
    response = client.post(
        "/api/analyze",
        json={"password": "password123"},
    )

    assert response.status_code == 200
    assert "score" in response.json()
    assert response.headers["cache-control"] == "no-store"


def test_generate_endpoint():
    response = client.post(
        "/api/generate",
        json={"length": 20},
    )

    assert response.status_code == 200
    assert response.json()["length"] == 20
    assert len(response.json()["password"]) == 20
    assert response.headers["cache-control"] == "no-store"


def test_breach_check_endpoint(monkeypatch):
    def mock_check(password):
        return {
            "checked": True,
            "exposed": True,
            "exposure_count": 100,
        }

    monkeypatch.setattr(
        "app.main.check_password_breach",
        mock_check,
    )

    response = client.post(
        "/api/breach-check",
        json={"password": "password123"},
    )

    assert response.status_code == 200
    assert response.json()["exposed"] is True
    assert response.headers["cache-control"] == "no-store"


def test_analyze_rejects_empty_password():
    response = client.post(
        "/api/analyze",
        json={"password": ""},
    )

    assert response.status_code == 422
    assert response.headers["cache-control"] == "no-store"


def test_generate_rejects_invalid_length():
    response = client.post(
        "/api/generate",
        json={"length": 8},
    )

    assert response.status_code == 422


def test_breach_check_service_failure(monkeypatch):
    def mock_failure(password):
        raise BreachCheckError("Service unavailable.")

    monkeypatch.setattr(
        "app.main.check_password_breach",
        mock_failure,
    )

    response = client.post(
        "/api/breach-check",
        json={"password": "password123"},
    )

    assert response.status_code == 503


def test_history_check_new_password(monkeypatch):
    def mock_history_check(profile_id, password):
        return {
            "checked": True,
            "reused": False,
            "message": "Password has not appeared in your saved history.",
        }

    monkeypatch.setattr(
        "app.main.check_and_save_password",
        mock_history_check,
    )

    response = client.post(
        "/api/history/check",
        json={
            "profile_id": "test-profile",
            "password": "CipherGaugeTest!927",
        },
    )

    assert response.status_code == 200
    assert response.json()["checked"] is True
    assert response.json()["reused"] is False
    assert response.headers["cache-control"] == "no-store"


def test_history_check_reused_password(monkeypatch):
    def mock_history_check(profile_id, password):
        return {
            "checked": True,
            "reused": True,
            "message": "This password was used previously.",
        }

    monkeypatch.setattr(
        "app.main.check_and_save_password",
        mock_history_check,
    )

    response = client.post(
        "/api/history/check",
        json={
            "profile_id": "test-profile",
            "password": "CipherGaugeTest!927",
        },
    )

    assert response.status_code == 200
    assert response.json()["checked"] is True
    assert response.json()["reused"] is True
    assert response.headers["cache-control"] == "no-store"


def test_history_clear_endpoint(monkeypatch):
    def mock_clear_history(profile_id):
        return {
            "cleared": True,
            "deleted_count": 3,
        }

    monkeypatch.setattr(
        "app.main.clear_password_history",
        mock_clear_history,
    )

    response = client.request(
        "DELETE",
        "/api/history/clear",
        json={"profile_id": "test-profile"},
    )

    assert response.status_code == 200
    assert response.json()["cleared"] is True
    assert response.json()["deleted_count"] == 3
    assert response.headers["cache-control"] == "no-store"


def test_history_check_rejects_empty_profile_id():
    response = client.post(
        "/api/history/check",
        json={
            "profile_id": "",
            "password": "CipherGaugeTest!927",
        },
    )

    assert response.status_code == 422
