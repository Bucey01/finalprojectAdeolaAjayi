"""Phase 3.1 tests: the NVD API client.

No test contacts NVD. The fake_nvd fixture replaces requests.get with a
function that returns prepared responses and records what was asked for.
"""

import json
from pathlib import Path

import pytest
import requests

from app.nvd import NVDError, fetch_cve, normalize_cve_id, search_cves

# A real NVD response for CVE-2021-44228 (Log4Shell), trimmed to the fields we use.
LOG4SHELL = json.loads((Path(__file__).parent / "data" / "nvd_cve_2021_44228.json").read_text())


class FakeResponse:
    def __init__(self, data=None, status_code=200, headers=None):
        self.data, self.status_code, self.headers = data, status_code, headers or {}

    def json(self):
        if self.data is None:
            raise ValueError("not JSON")
        return self.data


class FakeNVD:
    """Stands in for requests.get: hands out queued replies, records each call."""

    def __init__(self):
        self.replies, self.calls = [], []

    def get(self, url, **kwargs):
        self.calls.append({"url": url, **kwargs})
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


@pytest.fixture
def fake_nvd(app, monkeypatch):
    fake = FakeNVD()
    monkeypatch.setattr("app.nvd.requests.get", fake.get)
    with app.app_context():  # the client reads its settings from the app
        yield fake


def make_response(*cves, total=None):
    """Build an NVD-style reply from simple CVE records."""
    return FakeResponse({
        "totalResults": len(cves) if total is None else total,
        "vulnerabilities": [{"cve": cve} for cve in cves],
    })


def make_cve(cve_id="CVE-2026-0001", published="2026-01-01T00:00:00.000", metrics=None):
    return {
        "id": cve_id,
        "published": published,
        "descriptions": [{"lang": "es", "value": "Hola"}, {"lang": "en", "value": "Example flaw"}],
        "metrics": metrics or {},
    }


# ---- CVE ID validation ----

def test_cve_id_is_cleaned_up():
    assert normalize_cve_id("  cve-2021-44228 ") == "CVE-2021-44228"


@pytest.mark.parametrize("bad_id", ["", "log4j", "CVE-21-44228", "CVE-2021-123", "CVE-2021-44228&x=1"])
def test_invalid_cve_id_is_rejected_without_calling_nvd(fake_nvd, bad_id):
    with pytest.raises(NVDError, match="valid CVE ID"):
        fetch_cve(bad_id)
    assert fake_nvd.calls == []


# ---- Looking up one CVE ----

def test_fetch_cve_parses_a_real_nvd_response(fake_nvd):
    fake_nvd.replies = [FakeResponse(LOG4SHELL)]
    cve = fetch_cve("CVE-2021-44228")
    assert "Log4j2" in cve.pop("description")
    assert cve == {
        "cve_id": "CVE-2021-44228",
        "severity": "CRITICAL",
        "cvss_score": 10.0,
        "cvss_version": "3.1",
        "published": "2021-12-10",
        "known_exploited": True,
    }
    assert fake_nvd.calls[0]["params"] == {"cveId": "CVE-2021-44228"}
    assert fake_nvd.calls[0]["timeout"] > 0


def test_unknown_cve_returns_none(fake_nvd):
    fake_nvd.replies = [make_response()]
    assert fetch_cve("CVE-1999-99999999") is None


def test_english_description_is_used(fake_nvd):
    fake_nvd.replies = [make_response(make_cve())]
    assert fetch_cve("CVE-2026-0001")["description"] == "Example flaw"


# ---- Choosing a CVSS score ----

def test_cve_without_a_score_is_unknown_not_zero(fake_nvd):
    # ssvcV203 is a real entry under "metrics" that is not a CVSS score
    fake_nvd.replies = [make_response(make_cve(metrics={"ssvcV203": [{"ssvcData": {}}]}))]
    cve = fetch_cve("CVE-2026-0001")
    assert cve["cvss_score"] is None
    assert cve["severity"] == "UNKNOWN"
    assert cve["known_exploited"] is False


def test_cvss_2_severity_is_found(fake_nvd):
    metrics = {"cvssMetricV2": [
        {"type": "Primary", "baseSeverity": "HIGH", "cvssData": {"version": "2.0", "baseScore": 7.5}},
    ]}
    fake_nvd.replies = [make_response(make_cve(metrics=metrics))]
    cve = fetch_cve("CVE-2026-0001")
    assert (cve["cvss_score"], cve["severity"], cve["cvss_version"]) == (7.5, "HIGH", "2.0")


def test_primary_cvss_3_1_score_is_preferred(fake_nvd):
    def entry(kind, version, score, severity):
        return {"type": kind, "cvssData": {
            "version": version, "baseScore": score, "baseSeverity": severity}}
    metrics = {
        "cvssMetricV40": [entry("Primary", "4.0", 9.9, "CRITICAL")],
        "cvssMetricV31": [entry("Secondary", "3.1", 9.1, "CRITICAL"),
                          entry("Primary", "3.1", 6.5, "MEDIUM")],
    }
    fake_nvd.replies = [make_response(make_cve(metrics=metrics))]
    assert fetch_cve("CVE-2026-0001")["cvss_score"] == 6.5


# ---- Keyword search ----

def test_search_asks_for_the_last_page_and_sorts_newest_first(fake_nvd):
    old = make_cve("CVE-1999-0001", "1999-01-01T00:00:00.000")
    newer = make_cve("CVE-2026-0001", "2026-01-01T00:00:00.000")
    newest = make_cve("CVE-2026-0002", "2026-02-01T00:00:00.000")
    fake_nvd.replies = [make_response(old, total=50), make_response(newer, newest, total=50)]

    results = search_cves("openssl", limit=2)

    assert [cve["cve_id"] for cve in results] == ["CVE-2026-0002", "CVE-2026-0001"]
    assert fake_nvd.calls[1]["params"]["startIndex"] == 48


def test_search_with_few_results_needs_one_request(fake_nvd):
    fake_nvd.replies = [make_response(make_cve())]
    assert len(search_cves("openssl")) == 1
    assert len(fake_nvd.calls) == 1


@pytest.mark.parametrize("keyword", ["", "  ", "a", "x" * 101])
def test_search_rejects_bad_keywords_without_calling_nvd(fake_nvd, keyword):
    with pytest.raises(NVDError, match="keyword"):
        search_cves(keyword)
    assert fake_nvd.calls == []


# ---- API key ----

def test_api_key_is_optional(app, fake_nvd):
    fake_nvd.replies = [make_response(), make_response()]
    fetch_cve("CVE-2026-0001")
    app.config["NVD_API_KEY"] = "example-key"
    fetch_cve("CVE-2026-0001")
    assert fake_nvd.calls[0]["headers"] == {}
    assert fake_nvd.calls[1]["headers"] == {"apiKey": "example-key"}
    assert "example-key" not in fake_nvd.calls[1]["url"]  # a header, never in the URL


# ---- Failures become clear messages ----

@pytest.mark.parametrize("reply, message", [
    (requests.Timeout(), "too long"),
    (requests.ConnectionError("internal detail"), "Could not connect"),
    (FakeResponse(status_code=403), "request limit"),
    (FakeResponse(status_code=429), "request limit"),
    (FakeResponse(status_code=404, headers={"message": "Invalid apiKey."}), "rejected the API key"),
    (FakeResponse(status_code=503), "HTTP 503"),
    (FakeResponse(data=None), "could not be read"),
    (FakeResponse({"vulnerabilities": [{"unexpected": 1}]}), "unexpected format"),
])
def test_failures_raise_nvd_error(fake_nvd, reply, message):
    fake_nvd.replies = [reply]
    with pytest.raises(NVDError, match=message) as error:
        fetch_cve("CVE-2026-0001")
    assert "internal detail" not in str(error.value)
