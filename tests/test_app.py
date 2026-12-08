"""Phase 1 tests: app factory, configuration, routes, and error pages."""

import pytest

from app import create_app
from app.config import ProductionConfig


# ---- Application factory and configuration ----

def test_testing_config_is_used(app):
    assert app.config["TESTING"] is True


def test_development_config_has_debug_and_a_secret_key(db_path):
    app = create_app("development", {"DATABASE": db_path})
    assert app.config["DEBUG"] is True
    assert app.config["SECRET_KEY"]


def test_unknown_config_name_is_rejected():
    with pytest.raises(ValueError):
        create_app("not-a-real-config")


@pytest.mark.parametrize("bad_key", ["", "change-me", "too-short"])
def test_production_rejects_missing_or_placeholder_secret_key(monkeypatch, bad_key):
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", bad_key)
    with pytest.raises(RuntimeError):
        create_app("production")


def test_production_accepts_a_strong_secret_key(monkeypatch, db_path):
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", "a" * 64)
    app = create_app("production", {"DATABASE": db_path})
    assert app.config["DEBUG"] is False
    assert app.config["SESSION_COOKIE_SECURE"] is True


# ---- Pages ----

def test_homepage_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Cybersecurity Vulnerability Tracking Dashboard" in response.data


def test_navigation_links_for_visitors(client):
    html = client.get("/").data
    assert b'href="/"' in html
    assert b'href="/auth/login"' in html
    assert b'href="/auth/register"' in html


def test_empty_dashboard_shows_labels_and_next_step(client, auth):
    auth.register()
    auth.login()
    response = client.get("/dashboard")
    assert response.status_code == 200
    for label in [b"Critical", b"High", b"Medium", b"Low", b"Open", b"Overdue"]:
        assert label in response.data
    assert b"not tracking any vulnerabilities yet" in response.data
    assert b"Placeholder" not in response.data


def test_stylesheet_is_served(client):
    response = client.get("/static/css/style.css")
    assert response.status_code == 200
    assert "text/css" in response.content_type


# ---- Health check ----

def test_health_check_returns_ok_json(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


# ---- Error pages ----

def test_404_page(client):
    response = client.get("/this-page-does-not-exist")
    assert response.status_code == 404
    assert b"Page not found" in response.data


def test_500_page_hides_error_details(app):
    # Testing mode normally re-raises errors; turn that off to see the error page.
    app.config["PROPAGATE_EXCEPTIONS"] = False

    @app.route("/trigger-error")
    def trigger_error():
        raise RuntimeError("secret internal detail")

    response = app.test_client().get("/trigger-error")
    assert response.status_code == 500
    assert b"Something went wrong" in response.data
    assert b"secret internal detail" not in response.data


# ---- Security headers ----

def test_security_headers_are_set(client):
    headers = client.get("/").headers
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in headers["Content-Security-Policy"]
    assert "Strict-Transport-Security" not in headers  # only in production


def test_production_tells_browsers_to_use_only_https(monkeypatch, db_path):
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", "a" * 64)
    client = create_app("production", {"DATABASE": db_path}).test_client()
    assert client.get("/").headers["Strict-Transport-Security"] == "max-age=31536000"
