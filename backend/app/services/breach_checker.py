import hashlib

import httpx


HIBP_RANGE_URL = "https://api.pwnedpasswords.com/range/"
HIBP_TIMEOUT = 8.0


class BreachCheckError(Exception):
    """Raised when the breach-check service is unavailable."""


def check_password_breach(password: str) -> dict:
    """
    Check whether a password appears in known data breaches.

    Only the first five characters of its SHA-1 hash
    are sent to Have I Been Pwned.
    """

    if not isinstance(password, str):
        raise TypeError("Password must be a string.")

    if not password:
        raise ValueError("Password cannot be empty.")

    # SHA-1 is used only for HIBP lookup, not password storage.
    password_hash = hashlib.sha1(
        password.encode("utf-8")
    ).hexdigest().upper()

    prefix = password_hash[:5]
    suffix = password_hash[5:]

    try:
        response = httpx.get(
            f"{HIBP_RANGE_URL}{prefix}",
            headers={
                "Add-Padding": "true",
                "User-Agent": "CipherGauge/1.0",
            },
            timeout=HIBP_TIMEOUT,
        )
        response.raise_for_status()

    except httpx.HTTPError as error:
        raise BreachCheckError(
            "The breach-check service is temporarily unavailable."
        ) from error

    for line in response.text.splitlines():
        parts = line.strip().split(":")

        if len(parts) != 2:
            continue

        returned_suffix, count_text = parts

        if returned_suffix.upper() == suffix:
            try:
                count = int(count_text)
            except ValueError:
                continue

            if count > 0:
                return {
                    "checked": True,
                    "exposed": True,
                    "exposure_count": count,
                }

    return {
        "checked": True,
        "exposed": False,
        "exposure_count": 0,
    }