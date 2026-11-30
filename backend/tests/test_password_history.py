
import sqlite3

from app.services import password_history


def setup_database(tmp_path, monkeypatch):
    database_dir = tmp_path / "data"
    database_path = database_dir / "test.db"

    monkeypatch.setattr(
        password_history,
        "DATABASE_DIR",
        database_dir,
    )
    monkeypatch.setattr(
        password_history,
        "DATABASE_PATH",
        database_path,
    )

    password_history.initialize_database()
    return database_path


def test_new_password_is_saved(tmp_path, monkeypatch):
    setup_database(tmp_path, monkeypatch)

    result = password_history.check_and_save_password(
        "profile-one",
        "UniquePassword!123",
    )

    assert result["checked"] is True
    assert result["reused"] is False


def test_reused_password_is_detected(tmp_path, monkeypatch):
    setup_database(tmp_path, monkeypatch)

    password_history.check_and_save_password(
        "profile-one",
        "UniquePassword!123",
    )

    result = password_history.check_and_save_password(
        "profile-one",
        "UniquePassword!123",
    )

    assert result["checked"] is True
    assert result["reused"] is True


def test_profiles_have_separate_histories(tmp_path, monkeypatch):
    setup_database(tmp_path, monkeypatch)

    password_history.check_and_save_password(
        "profile-one",
        "UniquePassword!123",
    )

    result = password_history.check_and_save_password(
        "profile-two",
        "UniquePassword!123",
    )

    assert result["reused"] is False


def test_password_hash_not_plaintext_is_stored(tmp_path, monkeypatch):
    database_path = setup_database(tmp_path, monkeypatch)
    password = "UniquePassword!123"

    password_history.check_and_save_password(
        "profile-one",
        password,
    )

    with sqlite3.connect(database_path) as connection:
        stored_hash = connection.execute(
            "SELECT password_hash FROM password_history"
        ).fetchone()[0]

    assert password not in stored_hash
    assert stored_hash.startswith("$argon2id$")

def test_clear_password_history(tmp_path, monkeypatch):
    setup_database(tmp_path, monkeypatch)

    password_history.check_and_save_password(
        "profile-one",
        "UniquePassword!123",
    )

    result = password_history.clear_password_history(
        "profile-one"
    )

    assert result["cleared"] is True
    assert result["deleted_count"] == 1

    new_result = password_history.check_and_save_password(
        "profile-one",
        "UniquePassword!123",
    )

    assert new_result["reused"] is False


def test_clear_history_does_not_affect_other_profiles(
    tmp_path,
    monkeypatch,
):
    setup_database(tmp_path, monkeypatch)

    password_history.check_and_save_password(
        "profile-one",
        "UniquePassword!123",
    )
    password_history.check_and_save_password(
        "profile-two",
        "UniquePassword!123",
    )

    password_history.clear_password_history("profile-one")

    result = password_history.check_and_save_password(
        "profile-two",
        "UniquePassword!123",
    )

    assert result["reused"] is True