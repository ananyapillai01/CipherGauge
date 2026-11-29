
import pytest

from app.services.password_analyzer import (
    analyze_password,
    estimate_entropy,
    detect_patterns,
)


def test_empty_password():
    result = analyze_password("")

    assert result["length"] == 0
    assert result["strength"] == "Not evaluated"


def test_weak_password():
    result = analyze_password("password123")

    assert result["score"] <= 2
    assert result["strength"] in ["Very Weak", "Weak", "Fair"]


def test_strong_random_password():
    result = analyze_password("vR9!qT2#xL7@pM5$")

    assert result["score"] >= 3


def test_character_composition():
    result = analyze_password("Abc123!xyz")

    composition = result["composition"]

    assert composition["lowercase"] is True
    assert composition["uppercase"] is True
    assert composition["digits"] is True
    assert composition["symbols"] is True


def test_repeated_character_detection():
    patterns = detect_patterns("aaaaaa")

    assert any("Repeated" in pattern for pattern in patterns)


def test_numeric_sequence_detection():
    patterns = detect_patterns("hello123world")

    assert any("numeric" in pattern for pattern in patterns)


def test_entropy():
    assert estimate_entropy("") == 0
    assert estimate_entropy("abc") > 0


def test_password_is_not_returned():
    password = "MySecretPassword123!"
    result = analyze_password(password)

    assert password not in str(result)


def test_password_length_limit():
    with pytest.raises(ValueError):
        analyze_password("a" * 257)


def test_invalid_input():
    with pytest.raises(TypeError):
        analyze_password(None)