
import string
import pytest

from app.services.password_generator import generate_password


def test_default_password_length():
    password = generate_password()

    assert len(password) == 16


def test_custom_password_length():
    password = generate_password(24)

    assert len(password) == 24


def test_all_character_categories_present():
    password = generate_password()

    assert any(c in string.ascii_lowercase for c in password)
    assert any(c in string.ascii_uppercase for c in password)
    assert any(c in string.digits for c in password)
    assert any(c in string.punctuation for c in password)


@pytest.mark.parametrize("length", [0, 8, 11, 65, 100])
def test_invalid_password_length(length):
    with pytest.raises(ValueError):
        generate_password(length)


def test_generated_passwords_are_different():
    passwords = {generate_password() for _ in range(10)}

    assert len(passwords) > 1
