"""Database functions for tracked vulnerabilities.

Every function takes a user_id and only touches that user's records, so one
user can never see or change another user's list. There is no web code here,
which lets other parts of the project reuse these functions.
"""

from app.db import get_db


def add_vulnerability(user_id, cve):
    """Save a CVE from app.nvd to the user's list.

    Returns True if it was added, or False if the user already tracks it.
    """
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO vulnerabilities
            (user_id, cve_id, description, severity, cvss_score, cvss_version,
             published, known_exploited)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (user_id, cve_id) DO NOTHING
        """,
        (
            user_id, cve["cve_id"], cve["description"], cve["severity"],
            cve["cvss_score"], cve["cvss_version"], cve["published"],
            cve["known_exploited"],
        ),
    )
    db.commit()
    return cursor.rowcount == 1


def list_vulnerabilities(user_id):
    """Return all of the user's tracked vulnerabilities, latest import first."""
    return get_db().execute(
        "SELECT * FROM vulnerabilities WHERE user_id = ? ORDER BY id DESC", (user_id,)
    ).fetchall()


def tracked_cve_ids(user_id):
    """Return the set of CVE IDs the user already tracks."""
    rows = get_db().execute(
        "SELECT cve_id FROM vulnerabilities WHERE user_id = ?", (user_id,)
    )
    return {row["cve_id"] for row in rows}
