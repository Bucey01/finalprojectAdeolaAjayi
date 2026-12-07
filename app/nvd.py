"""Client for the NVD (National Vulnerability Database) CVE API 2.0.

This module only talks to NVD and simplifies its answers. It knows nothing
about web pages or the database. Other code uses two functions:

    fetch_cve("CVE-2021-44228")  -> one CVE as a dict, or None if NVD has no such CVE
    search_cves("openssl")       -> a list of CVE dicts, newest first

Every failure is raised as NVDError with a message that is safe to show a user.
"""

import re

import requests
from flask import current_app

CVE_ID_PATTERN = re.compile(r"CVE-[0-9]{4}-[0-9]{4,}")
TIMEOUT_SECONDS = 30
MAX_KEYWORD_LENGTH = 100

# Which CVSS score to use when a CVE has several. Version 3.1 comes first
# because most CVEs have one, so scores can be compared with each other.
CVSS_PREFERENCE = ["cvssMetricV31", "cvssMetricV30", "cvssMetricV40", "cvssMetricV2"]


class NVDError(Exception):
    """A lookup failed. The message is written for the user."""


def normalize_cve_id(text):
    """Return a clean CVE ID such as CVE-2021-44228, or raise NVDError."""
    cve_id = text.strip().upper()
    if not CVE_ID_PATTERN.fullmatch(cve_id):
        raise NVDError("Enter a valid CVE ID, for example CVE-2021-44228.")
    return cve_id


def fetch_cve(cve_id):
    """Look up one CVE by its ID. Returns None if NVD has no such CVE."""
    data = _request({"cveId": normalize_cve_id(cve_id)})
    cves = _parse_results(data)
    return cves[0] if cves else None


def search_cves(keyword, limit=20):
    """Return up to `limit` CVEs whose description matches, newest first."""
    keyword = keyword.strip()
    if not 2 <= len(keyword) <= MAX_KEYWORD_LENGTH:
        raise NVDError(f"Enter a keyword of 2 to {MAX_KEYWORD_LENGTH} characters.")

    params = {"keywordSearch": keyword, "resultsPerPage": limit}
    data = _request(params)

    # NVD lists the oldest CVEs first. If there are more matches than fit on
    # one page, ask again for the last page, which holds the newest ones.
    total = data.get("totalResults", 0)
    if total > limit:
        data = _request({**params, "startIndex": total - limit})

    return sorted(_parse_results(data), key=lambda cve: cve["published"], reverse=True)


def _request(params):
    """Send one GET request to NVD and return the decoded JSON."""
    api_key = current_app.config["NVD_API_KEY"]
    headers = {"apiKey": api_key} if api_key else {}  # the key is optional

    # noRejected leaves out withdrawn CVEs. NVD wants it without a value, so it
    # goes in the URL. requests safely encodes everything in params.
    url = current_app.config["NVD_API_URL"] + "?noRejected"
    try:
        response = requests.get(url, params=params, headers=headers, timeout=TIMEOUT_SECONDS)
    except requests.Timeout:
        raise NVDError("NVD took too long to respond. Please try again.") from None
    except requests.RequestException:
        raise NVDError("Could not connect to NVD. Please try again later.") from None

    if response.status_code in (403, 429):
        raise NVDError("NVD's request limit was reached. Wait 30 seconds and try again.")
    if response.status_code == 404 and "apikey" in response.headers.get("message", "").lower():
        raise NVDError("NVD rejected the API key. Check NVD_API_KEY in the .env file.")
    if response.status_code != 200:
        raise NVDError(f"NVD returned an error (HTTP {response.status_code}). Please try again later.")

    try:
        return response.json()
    except ValueError:
        raise NVDError("NVD sent a response that could not be read.") from None


def _parse_results(data):
    """Turn a whole NVD response into a list of simple CVE dicts."""
    try:
        return [_parse_cve(item["cve"]) for item in data.get("vulnerabilities", [])]
    except (KeyError, TypeError):
        raise NVDError("NVD sent data in an unexpected format.") from None


def _parse_cve(cve):
    """Keep only the fields this application needs from one CVE record."""
    description = next(
        (d["value"] for d in cve.get("descriptions", []) if d["lang"] == "en"),
        "No description available.",
    )
    score, severity, version = _pick_cvss(cve.get("metrics", {}))
    return {
        "cve_id": cve["id"],
        "description": description,
        "severity": severity,
        "cvss_score": score,
        "cvss_version": version,
        "published": cve["published"][:10],  # the date only: YYYY-MM-DD
        # NVD fills this in when CISA lists the CVE as exploited in real attacks.
        "known_exploited": "cisaExploitAdd" in cve,
    }


def _pick_cvss(metrics):
    """Return (score, severity, version) from the preferred CVSS entry.

    New CVEs often have no score yet. They get (None, "UNKNOWN", None), because
    a score of 0 would wrongly suggest that the vulnerability is harmless.
    """
    for name in CVSS_PREFERENCE:
        entries = metrics.get(name)
        if entries:
            # "Primary" is the main assessment; otherwise use the first one listed.
            entry = next((e for e in entries if e.get("type") == "Primary"), entries[0])
            cvss = entry["cvssData"]
            # CVSS 2 stores the severity next to cvssData, later versions inside it.
            severity = cvss.get("baseSeverity") or entry.get("baseSeverity") or "UNKNOWN"
            return cvss["baseScore"], severity.upper(), cvss["version"]
    return None, "UNKNOWN", None
