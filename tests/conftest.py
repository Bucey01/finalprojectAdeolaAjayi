"""Shared pytest fixtures. Every test gets its own temporary database file,
so tests never read or change the real database in instance/."""

import re

import pytest

from app import create_app

TEST_PASSWORD = "correct-horse-battery"


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "test.db")


@pytest.fixture
def app(db_path):
    return create_app("testing", {"DATABASE": db_path})


@pytest.fixture
def client(app):
    return app.test_client()


def get_csrf_token(client, url):
    """Load a page and read the CSRF token from its hidden form field."""
    html = client.get(url).get_data(as_text=True)
    match = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert match, f"No CSRF token found on {url}"
    return match.group(1)


class AuthActions:
    """Helpers that submit the real forms, including the CSRF token."""

    def __init__(self, client):
        self.client = client

    def register(self, username="analyst", password=TEST_PASSWORD, confirm=None):
        token = get_csrf_token(self.client, "/auth/register")
        return self.client.post("/auth/register", data={
            "csrf_token": token,
            "username": username,
            "password": password,
            "confirm_password": password if confirm is None else confirm,
        })

    def login(self, username="analyst", password=TEST_PASSWORD, next_url=None):
        url = "/auth/login" + (f"?next={next_url}" if next_url else "")
        token = get_csrf_token(self.client, url)
        return self.client.post(url, data={
            "csrf_token": token, "username": username, "password": password,
        })

    def logout(self):
        token = get_csrf_token(self.client, "/")  # the log-out form is in the nav bar
        return self.client.post("/auth/logout", data={"csrf_token": token})


@pytest.fixture
def auth(client):
    return AuthActions(client)
