import hashlib
import httpx
import pytest

from app.services.breach_checker import (
    check_password_breach,
    BreachCheckError,
)


def test_exposed_password(monkeypatch):
    password = "password"

    full_hash = hashlib.sha1(
        password.encode("utf-8")
    ).hexdigest().upper()

    prefix = full_hash[:5]
    suffix = full_hash[5:]

    class MockResponse:
        text = f"{suffix}:100"

        def raise_for_status(self):
            pass

    def mock_get(url, headers, timeout):
        assert url.endswith(prefix)
        assert headers["Add-Padding"] == "true"
        return MockResponse()

    monkeypatch.setattr(
        "app.services.breach_checker.httpx.get",
        mock_get,
    )

    result = check_password_breach(password)

    assert result["exposed"] is True
    assert result["exposure_count"] == 100


def test_password_not_found(monkeypatch):
    class MockResponse:
        text = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA:2"

        def raise_for_status(self):
            pass

    monkeypatch.setattr(
        "app.services.breach_checker.httpx.get",
        lambda *args, **kwargs: MockResponse(),
    )

    result = check_password_breach("UniqueTestPassword!928")

    assert result["exposed"] is False
    assert result["exposure_count"] == 0


def test_empty_password():
    with pytest.raises(ValueError):
        check_password_breach("")


def test_service_failure(monkeypatch):
    def mock_get(*args, **kwargs):
        raise httpx.TimeoutException("Request timed out")

    monkeypatch.setattr(
        "app.services.breach_checker.httpx.get",
        mock_get,
    )

    with pytest.raises(BreachCheckError):
        check_password_breach("SomePassword123!")