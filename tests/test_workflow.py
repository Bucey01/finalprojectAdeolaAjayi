"""Phase 4 tests: the remediation workflow, deadlines, notes, and history."""

import sqlite3
from datetime import date

import pytest

from app import create_app, vulnerabilities, workflow
from app.db import get_db
from app.workflow import WorkflowError
from tests.conftest import AuthActions, get_csrf_token
from tests.test_vulnerabilities import make_cve

TODAY = date(2026, 12, 8)


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch):
    """Pretend it is always December 8, 2026, so deadlines are predictable."""
    monkeypatch.setattr("app.workflow.today", lambda: TODAY)


@pytest.fixture
def tracked(app, auth):
    """Log in as user 1, who tracks one critical, known-exploited CVE (id 1)."""
    auth.register()
    auth.login()
    with app.app_context():
        vulnerabilities.add_vulnerability(1, make_cve())


def post(client, action, vulnerability_id=1, **data):
    data["csrf_token"] = get_csrf_token(client, "/vulnerabilities/")
    return client.post(f"/vulnerabilities/{vulnerability_id}/{action}", data=data, follow_redirects=True)


def current(app):
    """Return vulnerability 1 and its history as stored in the database."""
    with app.app_context():
        return vulnerabilities.get_vulnerability(1, 1), vulnerabilities.get_history(1, 1)


# ---- Rules: status changes ----

@pytest.mark.parametrize("old, new", [
    (old, new) for old in workflow.STATUSES for new in workflow.STATUSES
])
def test_every_status_change_follows_the_table(old, new):
    if new in workflow.TRANSITIONS[old]:
        workflow.check_status_change(old, new, "a note")
    else:
        with pytest.raises(WorkflowError, match="can only move to"):
            workflow.check_status_change(old, new, "a note")


@pytest.mark.parametrize("new", ["Mitigated", "Resolved", "Accepted Risk"])
def test_some_statuses_need_a_note(new):
    with pytest.raises(WorkflowError, match="Add a note"):
        workflow.check_status_change("In Progress", new, "")


# ---- Rules: deadlines ----

@pytest.mark.parametrize("severity, exploited, expected", [
    ("CRITICAL", False, "2026-12-23"),
    ("HIGH", False, "2027-01-07"),
    ("MEDIUM", False, "2027-03-08"),
    ("LOW", False, "2027-06-06"),
    ("UNKNOWN", False, "2027-01-07"),
    ("LOW", True, "2026-12-22"),  # known exploited: 14 days at any severity
])
def test_default_deadlines(severity, exploited, expected):
    assert workflow.default_due_date(severity, exploited) == expected


@pytest.mark.parametrize("status, due_date, expected", [
    ("Open", "2026-12-07", True),
    ("Open", "2026-12-08", False),  # due today is not late yet
    ("Mitigated", "2026-12-07", True),  # the permanent fix is still due
    ("Resolved", "2026-12-07", False),
    ("Accepted Risk", "2026-12-07", False),
])
def test_overdue(status, due_date, expected):
    assert workflow.is_overdue(status, due_date) is expected


# ---- Status page and history ----

def test_import_starts_open_with_a_deadline(app, client, tracked):
    vulnerability, history = current(app)
    assert (vulnerability["status"], vulnerability["due_date"]) == ("Open", "2026-12-22")
    assert history == []
    html = client.get("/vulnerabilities/1").get_data(as_text=True)
    assert "<option>In Progress</option>" in html
    assert "<option>Resolved</option>" not in html  # only allowed moves are offered


def test_full_workflow_is_recorded(app, client, tracked):
    assert b"Status updated." in post(client, "status", status="In Progress").data
    post(client, "status", status="Mitigated", note="Blocked the port")
    html = post(client, "status", status="Resolved", note="Installed 2.17.1").get_data(as_text=True)
    assert "Installed 2.17.1" in html
    vulnerability, history = current(app)
    assert vulnerability["status"] == "Resolved"
    assert [(h["action"], h["note"]) for h in history] == [  # newest first
        ("Status changed from Mitigated to Resolved", "Installed 2.17.1"),
        ("Status changed from In Progress to Mitigated", "Blocked the port"),
        ("Status changed from Open to In Progress", ""),
    ]


@pytest.mark.parametrize("data, message", [
    ({"status": "Resolved", "note": "done"}, b"can only move to"),
    ({"status": "Accepted Risk", "note": "   "}, b"Add a note"),
    ({"status": "Nonsense", "note": "x"}, b"can only move to"),
    ({"status": "In Progress", "note": "x" * 2001}, b"at most 2000"),
])
def test_rejected_status_change_saves_nothing(app, client, tracked, data, message):
    assert message in post(client, "status", **data).data
    vulnerability, history = current(app)
    assert vulnerability["status"] == "Open"
    assert history == []


def test_status_and_history_are_saved_together(app, tracked):
    with app.app_context():
        get_db().execute("DROP TABLE remediation_history")  # make the second step fail
        with pytest.raises(sqlite3.OperationalError):
            vulnerabilities.change_status(1, 1, "In Progress")
        assert vulnerabilities.get_vulnerability(1, 1)["status"] == "Open"


# ---- Due date and notes ----

def test_change_due_date_and_overdue_label(app, client, tracked):
    assert b"badge-overdue" not in client.get("/vulnerabilities/1").data
    html = post(client, "due-date", due_date="2026-12-01").data
    assert b"Due date updated." in html and b"badge-overdue" in html
    vulnerability, history = current(app)
    assert vulnerability["due_date"] == "2026-12-01"
    assert history[0]["action"] == "Due date changed from 2026-12-22 to 2026-12-01"


@pytest.mark.parametrize("bad_date, message", [
    ("", b"valid due date"), ("tomorrow", b"valid due date"), ("2026-02-30", b"valid due date"),
    ("2026-12-22", b"already the due date"),
])
def test_bad_due_date_saves_nothing(app, client, tracked, bad_date, message):
    assert message in post(client, "due-date", due_date=bad_date).data
    vulnerability, history = current(app)
    assert vulnerability["due_date"] == "2026-12-22"
    assert history == []


def test_notes_are_saved_and_escaped(app, client, tracked):
    html = post(client, "notes", note="Line 1\r\n<script>alert(1)</script>").data
    assert b"Note added." in html
    assert b"<script>" not in html
    assert current(app)[1][0]["note"] == "Line 1\n<script>alert(1)</script>"


def test_empty_note_is_rejected(app, client, tracked):
    assert b"Write something" in post(client, "notes", note="  ").data
    assert current(app)[1] == []


# ---- Filters on the list page ----

def test_filters_and_order(app, client, tracked):
    with app.app_context():
        vulnerabilities.add_vulnerability(1, make_cve(
            "CVE-2026-0002", severity="LOW", known_exploited=False, description="OpenSSL 100% bug"))
        vulnerabilities.add_vulnerability(1, make_cve("CVE-2026-0003", severity="HIGH"))
        vulnerabilities.change_due_date(1, 3, "2026-12-01")
        vulnerabilities.change_status(1, 1, "Accepted Risk", "Not used here")

        def ids(**filters):
            return [v["id"] for v in vulnerabilities.list_vulnerabilities(1, **filters)]
        assert ids() == [3, 2, 1]  # nearest deadline first, finished work last
        assert ids(status="Accepted Risk") == [1]
        assert ids(severity="LOW") == [2]
        assert ids(overdue_only=True) == [3]
        assert ids(text="openssl") == [2]
        assert ids(text="cve-2026") == [3, 2]
        assert ids(text="%") == [2]  # plain text, not a wildcard
        assert ids(status="Open", severity="CRITICAL") == []

    html = client.get("/vulnerabilities/?status=Open&overdue=1").data
    assert b"1 matching vulnerability." in html and b"CVE-2026-0003" in html
    assert b"CVE-2026-0002" not in html
    assert b"No tracked vulnerabilities match" in client.get("/vulnerabilities/?text=zzz").data


# ---- Access ----

ACTIONS = {
    "status": {"status": "In Progress"}, "due-date": {"due_date": "2027-01-01"}, "notes": {"note": "x"},
}


@pytest.mark.parametrize("action", ACTIONS)
def test_changes_need_login_and_csrf_token(app, client, auth, tracked, action):
    assert client.post(f"/vulnerabilities/1/{action}", data=ACTIONS[action]).status_code == 400
    auth.logout()
    token = get_csrf_token(client, "/auth/login")
    response = client.post(f"/vulnerabilities/1/{action}", data={"csrf_token": token, **ACTIONS[action]})
    assert response.headers["Location"] == "/auth/login"
    assert current(app)[1] == []


def test_other_users_cannot_see_or_change_it(app, client, tracked):
    other_client = app.test_client()
    other = AuthActions(other_client)
    other.register(username="second")
    other.login(username="second")
    assert other_client.get("/vulnerabilities/1").status_code == 404
    for action, data in ACTIONS.items():
        assert post(other_client, action, **data).status_code == 404
    vulnerability, history = current(app)
    assert (vulnerability["status"], vulnerability["due_date"], history) == ("Open", "2026-12-22", [])


@pytest.mark.parametrize("missing_id", ["999", "9" * 30])
def test_missing_vulnerability_is_404(client, tracked, missing_id):
    response = client.get(f"/vulnerabilities/{missing_id}")
    assert response.status_code == 404
    assert b"Page not found" in response.data


# ---- Upgrading a Phase 3 database ----

def test_phase_3_database_is_upgraded_without_losing_data(db_path):
    old = sqlite3.connect(db_path)
    old.executescript("""
        CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now')));
        CREATE TABLE vulnerabilities (id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            cve_id TEXT NOT NULL, description TEXT NOT NULL, severity TEXT NOT NULL,
            cvss_score REAL, cvss_version TEXT, published TEXT NOT NULL,
            known_exploited INTEGER NOT NULL DEFAULT 0,
            imported_at TEXT NOT NULL DEFAULT (datetime('now')), UNIQUE (user_id, cve_id));
        INSERT INTO users (username, password_hash) VALUES ('analyst', 'x');
        INSERT INTO vulnerabilities (user_id, cve_id, description, severity, published, imported_at)
            VALUES (1, 'CVE-2026-0001', 'Old record', 'HIGH', '2026-01-01', '2026-12-01 10:00:00');
    """)
    old.close()

    app = create_app("testing", {"DATABASE": db_path})
    create_app("testing", {"DATABASE": db_path})  # a second start changes nothing
    with app.app_context():
        row = vulnerabilities.get_vulnerability(1, 1)
        assert (row["description"], row["status"]) == ("Old record", "Open")
        assert row["due_date"] == "2026-12-31"  # 30 days after it was imported
        vulnerabilities.change_status(1, 1, "In Progress")
        with pytest.raises(sqlite3.IntegrityError):  # the database also checks the status
            get_db().execute("UPDATE vulnerabilities SET status = 'Nonsense'")
