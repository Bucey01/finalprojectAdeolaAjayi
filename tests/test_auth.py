"""Phase 2 tests: registration, login, logout, sessions, and CSRF protection."""

import pytest

from app.auth import MAX_FAILED_LOGINS, is_safe_next_url
from app.db import get_db


# ---- Registration ----

def test_register_page_loads(client):
    response = client.get("/auth/register")
    assert response.status_code == 200
    assert b"Create an account" in response.data


def test_register_success_redirects_to_login(auth):
    response = auth.register()
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/auth/login")


@pytest.mark.parametrize("username, password, confirm, message", [
    ("ab", "correct-horse-battery", None, b"Username must be 3 to 30 characters"),
    ("bad name!", "correct-horse-battery", None, b"Username must be 3 to 30 characters"),
    ("analyst", "short", None, b"Password must be 12 to 128 characters"),
    ("analyst", "correct-horse-battery", "different-password", b"Passwords do not match"),
])
def test_register_validation(auth, username, password, confirm, message):
    response = auth.register(username=username, password=password, confirm=confirm)
    assert response.status_code == 400
    assert message in response.data


# ---- Login and logout ----

def test_login_success_goes_to_dashboard(client, auth):
    auth.register()
    response = auth.login()
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")
    with client.session_transaction() as session:
        assert session["user_id"] == 1


@pytest.mark.parametrize("username, password", [
    ("analyst", "wrong-password-123"),
    ("nobody", "correct-horse-battery"),
])
def test_login_failure_gives_one_generic_message(auth, username, password):
    auth.register()
    response = auth.login(username=username, password=password)
    assert response.status_code == 401
    assert b"Invalid username or password." in response.data


def test_login_username_is_case_insensitive(auth):
    auth.register(username="Analyst")
    assert auth.login(username="analyst").status_code == 302


def test_logout_clears_session(client, auth):
    auth.register()
    auth.login()
    response = auth.logout()
    assert response.status_code == 302
    with client.session_transaction() as session:
        assert "user_id" not in session
    assert client.get("/dashboard").status_code == 302  # locked again


def test_logout_requires_post(client):
    assert client.get("/auth/logout").status_code == 405


def test_navigation_for_logged_in_user(client, auth):
    auth.register()
    auth.login()
    html = client.get("/").data
    assert b"Signed in as" in html
    assert b"Log out" in html
    assert b'href="/dashboard"' in html


# ---- Login limit ----

def fail_logins(auth, times=MAX_FAILED_LOGINS, username="analyst"):
    for _ in range(times):
        assert auth.login(username=username, password="wrong-password-123").status_code == 401


def test_login_is_blocked_after_too_many_failures(client, auth):
    auth.register()
    fail_logins(auth)
    response = auth.login()  # even the correct password has to wait
    assert response.status_code == 429
    assert b"Too many failed logins" in response.data
    assert client.get("/dashboard").status_code == 302  # not logged in


def test_login_limit_ignores_upper_and_lower_case(auth):
    auth.register()
    fail_logins(auth, username="ANALYST")
    assert auth.login(username="analyst").status_code == 429


def test_login_limit_is_the_same_for_unknown_usernames(auth):
    fail_logins(auth, username="nobody")
    assert auth.login(username="nobody").status_code == 429


def test_login_limit_does_not_affect_other_users(auth):
    auth.register()
    fail_logins(auth, username="someone-else")
    assert auth.login().status_code == 302


def test_successful_login_resets_the_limit(auth):
    auth.register()
    fail_logins(auth, times=MAX_FAILED_LOGINS - 1)
    assert auth.login().status_code == 302
    auth.logout()
    fail_logins(auth, times=MAX_FAILED_LOGINS - 1)
    assert auth.login().status_code == 302


def test_login_works_again_after_the_waiting_time(app, auth):
    auth.register()
    fail_logins(auth)
    assert auth.login().status_code == 429  # a blocked attempt does not extend the wait
    with app.app_context():
        db = get_db()
        db.execute("UPDATE login_attempts SET attempted_at = datetime('now', '-15 minutes')")
        db.commit()
    assert auth.login().status_code == 302


def test_impossible_usernames_are_not_stored(app, auth):
    fail_logins(auth, times=1, username="x" * 5000)
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM login_attempts").fetchone()[0] == 0


# ---- Protected routes and sessions ----

def test_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/auth/login?next=/dashboard" in response.headers["Location"]


def test_login_returns_user_to_requested_page(auth):
    auth.register()
    response = auth.login(next_url="/dashboard")
    assert response.headers["Location"].endswith("/dashboard")


def test_login_ignores_external_next_url(auth):
    auth.register()
    response = auth.login(next_url="https://evil.example.com")
    assert "evil.example.com" not in response.headers["Location"]


@pytest.mark.parametrize("target, expected", [
    ("/dashboard", True),
    ("https://evil.example.com", False),
    ("//evil.example.com", False),
    ("/\\evil.example.com", False),
    ("", False),
])
def test_is_safe_next_url(target, expected):
    assert is_safe_next_url(target) is expected


def test_login_starts_a_fresh_session(client, auth):
    auth.register()
    with client.session_transaction() as session:
        session["planted"] = "value from before login"
    auth.login()
    with client.session_transaction() as session:
        assert "planted" not in session  # old session data is discarded
        assert session.permanent is True  # expires after the configured lifetime


def test_session_cookie_flags(client, auth):
    auth.register()
    response = auth.login()
    cookie = response.headers["Set-Cookie"]
    assert "HttpOnly" in cookie
    assert "SameSite=Lax" in cookie


def test_deleted_user_is_logged_out(app, client, auth):
    from app.db import get_db
    auth.register()
    auth.login()
    with app.app_context():
        db = get_db()
        db.execute("DELETE FROM users")
        db.commit()
    assert client.get("/dashboard").status_code == 302


# ---- CSRF protection ----

def test_post_without_csrf_token_is_rejected(client):
    response = client.post("/auth/login", data={"username": "a", "password": "b"})
    assert response.status_code == 400
    assert b"Bad request" in response.data


def test_post_with_wrong_csrf_token_is_rejected(client):
    client.get("/auth/login")  # creates a real token in the session
    response = client.post("/auth/login", data={
        "csrf_token": "forged-token", "username": "a", "password": "b",
    })
    assert response.status_code == 400


def test_register_without_csrf_token_creates_no_user(app, client):
    client.post("/auth/register", data={
        "username": "attacker", "password": "correct-horse-battery",
        "confirm_password": "correct-horse-battery",
    })
    from app.db import get_db
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0


def test_logout_without_csrf_token_is_rejected(client, auth):
    auth.register()
    auth.login()
    assert client.post("/auth/logout").status_code == 400
    assert client.get("/dashboard").status_code == 200  # still logged in


def test_csrf_token_with_non_ascii_characters_is_rejected(client):
    client.get("/auth/login")  # creates a real token in the session
    response = client.post("/auth/login", data={
        "csrf_token": "é", "username": "a", "password": "b",
    })
    assert response.status_code == 400
