"""Phase 2 tests: SQLite database setup and password storage."""

import sqlite3

from app import create_app
from app.db import get_db
from tests.conftest import TEST_PASSWORD


def test_database_file_and_users_table_are_created(app, db_path):
    conn = sqlite3.connect(db_path)
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    conn.close()
    assert "users" in tables


def test_init_db_keeps_existing_data(app, auth, db_path):
    auth.register()
    create_app("testing", {"DATABASE": db_path})  # runs the schema again
    with app.app_context():
        count = get_db().execute("SELECT COUNT(*) FROM users").fetchone()[0]
    assert count == 1


def test_init_db_command(app):
    result = app.test_cli_runner().invoke(args=["init-db"])
    assert "Database ready" in result.output


def test_connection_is_closed_after_request(app):
    with app.app_context():
        db = get_db()
        assert get_db() is db  # one connection is reused within a request
    try:
        db.execute("SELECT 1")
        assert False, "connection should be closed"
    except sqlite3.ProgrammingError:
        pass


def test_password_is_stored_as_a_hash(app, auth):
    auth.register(username="hashcheck")
    with app.app_context():
        row = get_db().execute(
            "SELECT password_hash FROM users WHERE username = ?", ("hashcheck",)
        ).fetchone()
    assert row["password_hash"] != TEST_PASSWORD
    assert TEST_PASSWORD not in row["password_hash"]
    assert row["password_hash"].startswith(("scrypt:", "pbkdf2:"))


def test_same_password_gets_different_hashes(app, auth):
    auth.register(username="userone")
    auth.register(username="usertwo")
    with app.app_context():
        hashes = [r[0] for r in get_db().execute("SELECT password_hash FROM users")]
    assert hashes[0] != hashes[1]  # each hash has its own random salt


def test_usernames_are_unique_ignoring_case(app, auth):
    auth.register(username="Analyst")
    response = auth.register(username="analyst")
    assert b"already taken" in response.data
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM users").fetchone()[0] == 1


def test_sql_injection_in_username_is_treated_as_text(app, auth):
    response = auth.login(username="' OR '1'='1", password="anything-at-all")
    assert response.status_code == 401
    with app.app_context():
        assert get_db().execute("SELECT name FROM sqlite_master WHERE name='users'").fetchone()
