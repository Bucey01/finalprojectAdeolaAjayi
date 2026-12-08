"""Phase 5 tests: the prioritization model, the dashboard, and the JSON export."""

import json
import re
from datetime import date

import pytest

from app import vulnerabilities
from app.priority import prioritize
from tests.test_vulnerabilities import make_cve


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch):
    monkeypatch.setattr("app.workflow.today", lambda: date(2026, 12, 8))


def record(cvss=5.0, exploited=False, due="2027-06-01", status="Open"):
    return {"cvss_score": cvss, "known_exploited": exploited, "due_date": due, "status": status}


# ---- The model ----

@pytest.mark.parametrize("vulnerability, score, level", [
    (record(cvss=10.0), 50, "High"),
    (record(cvss=10.0, exploited=True), 80, "Urgent"),
    (record(cvss=10.0, exploited=True, due="2026-12-07"), 100, "Urgent"),  # the maximum
    (record(cvss=10.0, due="2026-12-07"), 70, "Urgent"),  # exactly on the limit
    (record(cvss=5.0), 25, "Medium"),
    (record(cvss=4.0), 20, "Low"),
    (record(cvss=None), 35, "Medium"),  # counted as 7.0
    (record(cvss=5.0, due="2026-12-08"), 35, "Medium"),  # due today: soon, not overdue
    (record(cvss=5.0, due="2026-12-15"), 35, "Medium"),  # 7 days left
    (record(cvss=5.0, due="2026-12-16"), 25, "Medium"),  # 8 days left
    (record(cvss=10.0, status="Mitigated"), 30, "Medium"),
    (record(cvss=0.0, status="Mitigated"), 0, "Low"),  # never below zero
])
def test_scores_and_levels(vulnerability, score, level):
    result = prioritize(vulnerability)
    assert (result["score"], result["level"]) == (score, level)


def test_exploited_flaw_outranks_a_higher_cvss_score():
    exploited = prioritize(record(cvss=7.5, exploited=True))
    critical = prioritize(record(cvss=9.8))
    assert exploited["score"] > critical["score"]


def test_reasons_add_up_to_the_score():
    result = prioritize(record(cvss=9.8, exploited=True, due="2026-12-01", status="Mitigated"))
    assert [points for _, points in result["reasons"]] == [49, 30, 20, -20]
    assert result["score"] == 79


@pytest.mark.parametrize("status", ["Resolved", "Accepted Risk"])
def test_finished_work_has_no_priority(status):
    assert prioritize(record(status=status)) is None


# ---- Pages ----

@pytest.fixture
def four_tracked(app, auth):
    """User 1 tracks four CVEs; number 2 is overdue and number 4 is finished."""
    auth.register()
    auth.login()
    with app.app_context():
        for cve in [
            make_cve("CVE-2026-0001", cvss_score=9.8, known_exploited=False),
            make_cve("CVE-2026-0002", cvss_score=7.5, severity="HIGH"),
            make_cve("CVE-2026-0003", cvss_score=None, severity="UNKNOWN", known_exploited=False),
            make_cve("CVE-2026-0004"),
        ]:
            vulnerabilities.add_vulnerability(1, cve)
        vulnerabilities.change_due_date(1, 2, "2026-12-01")
        vulnerabilities.change_status(1, 4, "Accepted Risk", "Not used here")


def test_dashboard_figures(app, client, four_tracked):
    with app.app_context():
        summary = vulnerabilities.get_summary(1)
    assert (summary["total"], summary["unfinished"]) == (4, 3)
    assert summary["by_severity"] == {
        "CRITICAL": 1, "HIGH": 1, "MEDIUM": 0, "LOW": 0, "NONE": 0, "UNKNOWN": 1}
    assert summary["by_status"]["Open"] == 3
    assert summary["by_status"]["Accepted Risk"] == 1
    assert [v["id"] for v in summary["overdue"]] == [2]
    assert [v["id"] for v in summary["top"]] == [2, 1, 3]

    html = client.get("/dashboard").get_data(as_text=True)
    assert "3 of 4 tracked vulnerabilities still need work" in html
    assert "Overdue (1)" in html


def test_each_dashboard_number_matches_the_list_it_links_to(client, four_tracked):
    html = client.get("/dashboard").get_data(as_text=True)
    cards = re.findall(r'class="stat-card[^"]*"\s+href="([^"]+)".*?stat-value">(\d+)<', html, re.S)
    assert len(cards) == 10  # 5 severities (None is hidden at zero) and 5 statuses
    for url, count in cards:
        page = client.get(url.replace("&amp;", "&")).get_data(as_text=True)
        assert page.count("Manage remediation</a>") == int(count), url


def test_detail_page_explains_the_priority(client, four_tracked):
    html = client.get("/vulnerabilities/2").get_data(as_text=True)
    assert "Why priority 88 (Urgent)?" in html
    assert "+30" in html and "Known to be exploited" in html
    assert "Why priority" not in client.get("/vulnerabilities/4").get_data(as_text=True)


def test_dashboard_only_counts_the_users_own_records(app, four_tracked):
    with app.app_context():
        assert vulnerabilities.get_summary(2)["total"] == 0


# ---- JSON export for the Agent Skill ----

def test_export_command(app, four_tracked):
    result = app.test_cli_runner().invoke(args=["export-vulnerabilities", "analyst"])
    data = json.loads(result.output)
    assert data["today"] == "2026-12-08"
    assert [v["cve_id"][-1] for v in data["vulnerabilities"]] == ["2", "1", "3", "4"]
    assert data["vulnerabilities"][0]["priority"]["score"] == 88
    assert data["vulnerabilities"][3]["history"][0]["note"] == "Not used here"
    assert "password" not in result.output and "scrypt" not in result.output


def test_export_of_unknown_user(app):
    result = app.test_cli_runner().invoke(args=["export-vulnerabilities", "nobody"])
    assert result.exit_code == 1
    assert "no user named nobody" in result.output
