"""Phase 3.2 tests: searching NVD, importing CVEs, and the tracked list.

NVD itself is never contacted. The nvd fixture replaces the two client
functions; the client has its own tests in test_nvd.py.
"""

import sqlite3

import pytest

from app.db import get_db
from app.nvd import NVDError
from app.vulnerabilities import list_vulnerabilities
from tests.conftest import AuthActions, get_csrf_token


def make_cve(cve_id="CVE-2021-44228", **changes):
    return {
        "cve_id": cve_id, "description": "Example flaw", "severity": "CRITICAL",
        "cvss_score": 10.0, "cvss_version": "3.1", "published": "2021-12-10",
        "known_exploited": True, **changes,
    }


class FakeClient:
    """Stands in for fetch_cve and search_cves."""

    def __init__(self):
        self.cve, self.results, self.error, self.calls = make_cve(), [], None, []

    def fetch_cve(self, cve_id):
        self.calls.append(("fetch", cve_id))
        if self.error:
            raise self.error
        return self.cve

    def search_cves(self, keyword):
        self.calls.append(("search", keyword))
        if self.error:
            raise self.error
        return self.results


@pytest.fixture
def nvd(monkeypatch):
    fake = FakeClient()
    monkeypatch.setattr("app.nvd.fetch_cve", fake.fetch_cve)
    monkeypatch.setattr("app.nvd.search_cves", fake.search_cves)
    return fake


@pytest.fixture
def user(auth):
    """Register and log in as the first user (id 1)."""
    auth.register()
    auth.login()


def import_cve(client, cve_id="CVE-2021-44228", **extra):
    token = get_csrf_token(client, "/vulnerabilities/")  # the log-out form has a token
    return client.post(
        "/vulnerabilities/import", data={"csrf_token": token, "cve_id": cve_id, **extra},
        follow_redirects=True,
    )


def saved(app, user_id=1):
    with app.app_context():
        return [dict(row) for row in list_vulnerabilities(user_id)]


# ---- Access ----

@pytest.mark.parametrize("url", ["/vulnerabilities/", "/vulnerabilities/search?q=openssl"])
def test_pages_require_login(client, nvd, url):
    response = client.get(url)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]
    assert nvd.calls == []


def test_import_requires_login(app, client, nvd):
    token = get_csrf_token(client, "/auth/login")
    response = client.post("/vulnerabilities/import", data={"csrf_token": token, "cve_id": "CVE-2021-44228"})
    # No "next": after login the browser could not open a form-only address
    assert response.headers["Location"] == "/auth/login"
    assert nvd.calls == []


def test_import_requires_csrf_token(app, client, user, nvd):
    response = client.post("/vulnerabilities/import", data={"cve_id": "CVE-2021-44228"})
    assert response.status_code == 400
    assert saved(app) == []


def test_import_cannot_be_triggered_by_a_link(client, user):
    assert client.get("/vulnerabilities/import").status_code == 405


# ---- Search ----

def test_empty_search_page_does_not_call_nvd(client, user, nvd):
    assert client.get("/vulnerabilities/search").status_code == 200
    assert nvd.calls == []


@pytest.mark.parametrize("query, call", [
    ("cve-2021-44228", ("fetch", "cve-2021-44228")),
    ("openssl", ("search", "openssl")),
])
def test_search_recognizes_cve_ids_and_keywords(client, user, nvd, query, call):
    client.get("/vulnerabilities/search", query_string={"q": query})
    assert nvd.calls == [call]


def test_search_shows_results_and_saves_nothing(app, client, user, nvd):
    nvd.results = [make_cve(), make_cve("CVE-2026-0001", severity="UNKNOWN", cvss_score=None,
                                        cvss_version=None, known_exploited=False)]
    html = client.get("/vulnerabilities/search?q=log4j").get_data(as_text=True)
    assert "CVE-2021-44228" in html and "Known exploited" in html
    assert "CVE-2026-0001" in html and "No CVSS score yet" in html
    assert saved(app) == []


def test_search_without_matches(client, user, nvd):
    assert b"No vulnerabilities found" in client.get("/vulnerabilities/search?q=zzzz").data


def test_search_shows_nvd_errors(client, user, nvd):
    nvd.error = NVDError("NVD took too long to respond.")
    response = client.get("/vulnerabilities/search?q=openssl")
    assert b"NVD took too long to respond." in response.data


def test_search_marks_cves_already_tracked(client, user, nvd):
    import_cve(client)
    nvd.results = [make_cve()]
    html = client.get("/vulnerabilities/search?q=log4j").data
    assert b"Already tracked" in html
    assert b"Track this vulnerability" not in html


def test_text_from_users_and_nvd_is_escaped(client, user, nvd):
    nvd.results = [make_cve(description="<script>alert(1)</script>")]
    html = client.get("/vulnerabilities/search", query_string={"q": '"><script>x'}).data
    assert b"<script>" not in html
    assert b"&lt;script&gt;alert(1)" in html


# ---- Import and list ----

def test_import_saves_the_cve_and_lists_it(app, client, user, nvd):
    response = import_cve(client)
    assert b"was added to your tracked vulnerabilities" in response.data
    assert b"You are tracking 1 vulnerability." in response.data
    row = saved(app)[0]
    assert row["cve_id"] == "CVE-2021-44228"
    assert row["cvss_score"] == 10.0
    assert row["known_exploited"] == 1
    assert row["imported_at"]


def test_import_ignores_details_sent_by_the_browser(app, client, user, nvd):
    import_cve(client, severity="LOW", cvss_score="0.1", user_id="99")
    row = saved(app)[0]
    assert (row["severity"], row["cvss_score"], row["user_id"]) == ("CRITICAL", 10.0, 1)


def test_missing_score_is_saved_as_null(app, client, user, nvd):
    nvd.cve = make_cve(severity="UNKNOWN", cvss_score=None, cvss_version=None)
    assert b"No CVSS score yet" in import_cve(client).data
    assert saved(app)[0]["cvss_score"] is None


def test_importing_twice_keeps_one_record(app, client, user, nvd):
    import_cve(client)
    assert b"already tracking CVE-2021-44228" in import_cve(client).data
    assert len(saved(app)) == 1


def test_import_of_unknown_cve(app, client, user, nvd):
    nvd.cve = None
    assert b"NVD has no record of that CVE ID." in import_cve(client).data
    assert saved(app) == []


def test_import_shows_nvd_errors(app, client, user, nvd):
    nvd.error = NVDError("Could not connect to NVD.")
    assert b"Could not connect to NVD." in import_cve(client).data
    assert saved(app) == []


def test_empty_list_links_to_search(client, user):
    html = client.get("/vulnerabilities/").data
    assert b"not tracking any vulnerabilities yet" in html


# ---- Keeping users apart ----

def test_users_have_separate_lists(app, client, user, nvd):
    import_cve(client)

    other_client = app.test_client()
    other = AuthActions(other_client)
    other.register(username="second")
    other.login(username="second")
    assert b"CVE-2021-44228" not in other_client.get("/vulnerabilities/").data

    import_cve(other_client)  # the same CVE is allowed for a different user
    assert len(saved(app, user_id=1)) == 1
    assert len(saved(app, user_id=2)) == 1


def test_vulnerability_must_belong_to_a_real_user(app):
    with app.app_context(), pytest.raises(sqlite3.IntegrityError):
        get_db().execute(
            "INSERT INTO vulnerabilities (user_id, cve_id, description, severity, published)"
            " VALUES (999, 'CVE-2021-44228', 'x', 'LOW', '2021-12-10')"
        )
