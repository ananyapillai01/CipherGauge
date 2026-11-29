
import secrets
import string


def generate_password(length: int = 16) -> str:
    if not 12 <= length <= 64:
        raise ValueError("Password length must be between 12 and 64.")

    characters = (
        string.ascii_lowercase
        + string.ascii_uppercase
        + string.digits
        + string.punctuation
    )

    # Guarantee at least one character from each category.
    required = [
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.digits),
        secrets.choice(string.punctuation),
    ]

    remaining = [
        secrets.choice(characters)
        for _ in range(length - len(required))
    ]

    password = required + remaining
    secrets.SystemRandom().shuffle(password)

    return "".join(password)
