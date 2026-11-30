
import sqlite3
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError


BASE_DIR = Path(__file__).resolve().parents[2]
DATABASE_DIR = BASE_DIR / "data"
DATABASE_PATH = DATABASE_DIR / "ciphergauge.db"

MAX_HISTORY = 50

password_hasher = PasswordHasher(
    time_cost=2,
    memory_cost=19456,
    parallelism=1,
)


def get_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10,
    )
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS password_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_password_history_profile
            ON password_history(profile_id)
        """)


def check_and_save_password(
    profile_id: str,
    password: str,
) -> dict:
    if not profile_id or len(profile_id) > 64:
        raise ValueError("Invalid profile ID.")

    if not password:
        raise ValueError("Password cannot be empty.")

    with get_connection() as connection:
        entries = connection.execute(
            """
            SELECT id, password_hash
            FROM password_history
            WHERE profile_id = ?
            ORDER BY id DESC
            """,
            (profile_id,),
        ).fetchall()

        for entry in entries:
            try:
                password_hasher.verify(
                    entry["password_hash"],
                    password,
                )

                return {
                    "checked": True,
                    "reused": True,
                    "message": "This password was used previously.",
                }

            except VerifyMismatchError:
                continue

            except VerificationError:
                continue

        new_hash = password_hasher.hash(password)

        connection.execute(
            """
            INSERT INTO password_history (
                profile_id,
                password_hash
            )
            VALUES (?, ?)
            """,
            (profile_id, new_hash),
        )

        connection.execute(
            """
            DELETE FROM password_history
            WHERE profile_id = ?
            AND id NOT IN (
                SELECT id
                FROM password_history
                WHERE profile_id = ?
                ORDER BY id DESC
                LIMIT ?
            )
            """,
            (profile_id, profile_id, MAX_HISTORY),
        )

    return {
        "checked": True,
        "reused": False,
        "message": "Password has not appeared in your saved history.",
    }

def clear_password_history(profile_id: str) -> dict:
    if not profile_id or len(profile_id) > 64:
        raise ValueError("Invalid profile ID.")

    with get_connection() as connection:
        cursor = connection.execute(
            """
            DELETE FROM password_history
            WHERE profile_id = ?
            """,
            (profile_id,),
        )

    return {
        "cleared": True,
        "deleted_count": cursor.rowcount,
    }