
"""
CipherGauge - Password Analysis Engine

Evaluates password characteristics using zxcvbn and
supplementary security heuristics.

Raw passwords are processed in memory only.
They are never included in the returned analysis.
"""

import math
import re
import string

from zxcvbn import zxcvbn


KEYBOARD_PATTERNS = (
    "qwerty", "asdfgh", "zxcvbn",
    "12345", "09876", "qwertyuiop",
)

SEQUENCE_PATTERNS = (
    "abcdefghijklmnopqrstuvwxyz",
    "0123456789",
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
)

MAX_PASSWORD_LENGTH = 256


def estimate_entropy(password: str) -> float:
    """
    Estimate theoretical character-pool entropy.

    This is an upper-bound estimate, not a measure of
    actual password guessability.
    """
    if not password:
        return 0.0

    pool_size = 0

    if any(char in string.ascii_lowercase for char in password):
        pool_size += 26

    if any(char in string.ascii_uppercase for char in password):
        pool_size += 26

    if any(char in string.digits for char in password):
        pool_size += 10

    if any(char in string.punctuation for char in password):
        pool_size += len(string.punctuation)

    if any(char.isspace() for char in password):
        pool_size += 1

    if any(ord(char) > 127 for char in password):
        pool_size += 100

    if pool_size == 0:
        return 0.0

    return round(len(password) * math.log2(pool_size), 2)


def analyze_character_composition(password: str) -> dict:
    """Analyze password length and character composition."""

    return {
        "length": len(password),
        "lowercase": any(c.islower() for c in password),
        "uppercase": any(c.isupper() for c in password),
        "digits": any(c.isdigit() for c in password),
        "symbols": any(c in string.punctuation for c in password),
        "whitespace": any(c.isspace() for c in password),
        "unique_characters": len(set(password)),
    }


def detect_patterns(password: str) -> list[str]:
    """Detect common predictable password patterns."""

    findings = []
    normalized = password.lower()

    if len(password) >= 3 and len(set(password)) == 1:
        findings.append("Repeated character pattern detected.")

    if re.search(r"(.)\1{2,}", password):
        findings.append("Three or more consecutive repeated characters.")

    if re.search(r"(012|123|234|345|456|567|678|789|987|876|765)", normalized):
        findings.append("Sequential numeric pattern detected.")

    if re.search(r"(abc|bcd|cde|def|xyz|zyx)", normalized):
        findings.append("Sequential alphabetic pattern detected.")

    for pattern in KEYBOARD_PATTERNS:
        if pattern in normalized:
            findings.append("Common keyboard or numeric sequence detected.")
            break

    return findings


def generate_recommendations(
    password: str,
    composition: dict,
    patterns: list[str],
    feedback: dict,
) -> list[str]:
    """Generate actionable password improvement suggestions."""

    recommendations = []

    if composition["length"] < 12:
        recommendations.append(
            "Increase the password length to at least 12 characters."
        )

    if not composition["lowercase"]:
        recommendations.append("Consider including lowercase letters.")

    if not composition["uppercase"]:
        recommendations.append("Consider including uppercase letters.")

    if not composition["digits"]:
        recommendations.append("Consider including numbers.")

    if not composition["symbols"]:
        recommendations.append("Consider including special characters.")

    if composition["unique_characters"] < 6 and password:
        recommendations.append(
            "Avoid excessive character repetition."
        )

    if patterns:
        recommendations.append(
            "Avoid predictable sequences and repeated character patterns."
        )

    warning = feedback.get("warning", "")
    if warning:
        recommendations.append(warning)

    for suggestion in feedback.get("suggestions", []):
        if suggestion not in recommendations:
            recommendations.append(suggestion)

    if not recommendations:
        recommendations.append(
            "Your password passes the current checks. "
            "Consider using a unique password for every account."
        )

    return recommendations


def analyze_password(password: str) -> dict:
    """
    Perform comprehensive password analysis.

    The password is never returned or stored.
    """

    if not isinstance(password, str):
        raise TypeError("Password must be a string.")

    if len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError(
            f"Password must not exceed {MAX_PASSWORD_LENGTH} characters."
        )

    if not password:
        return {
            "valid": True,
            "score": 0,
            "strength": "Not evaluated",
            "length": 0,
            "entropy_bits": 0,
            "composition": analyze_character_composition(""),
            "patterns": [],
            "feedback": None,
            "recommendations": ["Enter a password to begin analysis."],
        }

    # zxcvbn estimates resistance to password guessing.
    result = zxcvbn(password)

    score = result["score"]
    strength_labels = {
        0: "Very Weak",
        1: "Weak",
        2: "Fair",
        3: "Strong",
        4: "Very Strong",
    }

    composition = analyze_character_composition(password)
    patterns = detect_patterns(password)

    feedback = {
        "warning": result["feedback"].get("warning", ""),
        "suggestions": result["feedback"].get("suggestions", []),
        "guesses_log10": round(
            math.log10(max(result["guesses"], 1)), 2
        ),
    }

    recommendations = generate_recommendations(
        password,
        composition,
        patterns,
        feedback,
    )

    return {
        "valid": True,
        "score": score,
        "strength": strength_labels[score],
        "length": composition["length"],
        "entropy_bits": estimate_entropy(password),
        "composition": composition,
        "patterns": patterns,
        "feedback": feedback,
        "recommendations": recommendations,
    }
