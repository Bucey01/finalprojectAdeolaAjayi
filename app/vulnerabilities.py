"""Database functions for tracked vulnerabilities and their remediation history.

Every function takes a user_id and only touches that user's records, so one
user can never see or change another user's list. There is no web code here,
which lets other parts of the project reuse these functions. The rules about
statuses and deadlines are in app/workflow.py, the ranking in app/priority.py.
"""

from app import priority, workflow
from app.db import get_db


class NotFoundError(Exception):
    """The vulnerability does not exist or belongs to another user."""


def add_vulnerability(user_id, cve):
    """Save a CVE from app.nvd to the user's list, with a default deadline.

    Returns True if it was added, or False if the user already tracks it.
    """
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO vulnerabilities
            (user_id, cve_id, description, severity, cvss_score, cvss_version,
             published, known_exploited, due_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (user_id, cve_id) DO NOTHING
        """,
        (
            user_id, cve["cve_id"], cve["description"], cve["severity"],
            cve["cvss_score"], cve["cvss_version"], cve["published"],
            cve["known_exploited"],
            workflow.default_due_date(cve["severity"], cve["known_exploited"]),
        ),
    )
    db.commit()
    return cursor.rowcount == 1


def list_vulnerabilities(user_id, text="", status="", severity="", overdue_only=False):
    """Return the user's vulnerabilities that match every filter given.

    The highest priority comes first and finished work last.
    """
    # Only fixed text is added to the SQL. All values go through ? placeholders.
    sql, values = "SELECT * FROM vulnerabilities WHERE user_id = ?", [user_id]
    if text:
        sql += " AND (instr(lower(cve_id), lower(?)) OR instr(lower(description), lower(?)))"
        values += [text, text]
    if status == workflow.UNFINISHED:
        sql += " AND status NOT IN (?, ?)"
        values += workflow.CLOSED_STATUSES
    elif status:
        sql += " AND status = ?"
        values.append(status)
    if severity:
        sql += " AND severity = ?"
        values.append(severity)

    found = [_with_calculated(row) for row in get_db().execute(sql, values)]
    if overdue_only:
        found = [v for v in found if v["overdue"]]
    return sorted(found, key=_sort_key)


def get_summary(user_id):
    """Return the figures for the dashboard."""
    everything = list_vulnerabilities(user_id)
    unfinished = [v for v in everything if v["priority"]]
    return {
        "total": len(everything),
        "unfinished": len(unfinished),
        "by_severity": {
            s: sum(v["severity"] == s for v in unfinished) for s in workflow.SEVERITIES
        },
        "by_status": {s: sum(v["status"] == s for v in everything) for s in workflow.STATUSES},
        "overdue": [v for v in unfinished if v["overdue"]],
        "top": unfinished[:5],  # the list is already in priority order
    }


def get_vulnerability(user_id, vulnerability_id):
    """Return one of the user's vulnerabilities, or raise NotFoundError."""
    row = get_db().execute(
        "SELECT * FROM vulnerabilities WHERE id = ? AND user_id = ?",
        (vulnerability_id, user_id),
    ).fetchone()
    if row is None:
        raise NotFoundError("Vulnerability not found.")
    return _with_calculated(row)


def find_by_cve_id(user_id, cve_id):
    """Return the user's record of a CVE, or raise NotFoundError."""
    row = get_db().execute(
        "SELECT * FROM vulnerabilities WHERE cve_id = ? AND user_id = ?", (cve_id, user_id)
    ).fetchone()
    if row is None:
        raise NotFoundError(f"{cve_id} is not in the tracked vulnerabilities.")
    return _with_calculated(row)


def get_full_record(user_id, vulnerability_id):
    """Return one vulnerability with its history, ready to be turned into JSON."""
    record = get_vulnerability(user_id, vulnerability_id)
    del record["user_id"]
    record["history"] = [
        {"when": h["created_at"], "action": h["action"], "note": h["note"]}
        for h in get_history(user_id, vulnerability_id)
    ]
    return record


def get_history(user_id, vulnerability_id):
    """Return the remediation history of one vulnerability, newest first."""
    get_vulnerability(user_id, vulnerability_id)  # checks that it belongs to the user
    return get_db().execute(
        "SELECT * FROM remediation_history WHERE vulnerability_id = ? ORDER BY id DESC",
        (vulnerability_id,),
    ).fetchall()


def change_status(user_id, vulnerability_id, new_status, note="", source=""):
    """Move a vulnerability to a new status, if the workflow allows it.

    source is added to the history entry when the change is not made on the website.
    """
    old_status = get_vulnerability(user_id, vulnerability_id)["status"]
    note = workflow.clean_note(note)
    workflow.check_status_change(old_status, new_status, note)
    action = f"Status changed from {old_status} to {new_status} {source}".strip()
    _save(
        user_id, vulnerability_id, action, note,
        "UPDATE vulnerabilities SET status = ? WHERE id = ? AND user_id = ?", new_status,
    )


def change_due_date(user_id, vulnerability_id, new_date):
    """Set a new deadline."""
    old_date = get_vulnerability(user_id, vulnerability_id)["due_date"]
    new_date = workflow.parse_due_date(new_date)
    if new_date == old_date:
        raise workflow.WorkflowError("That is already the due date.")
    _save(
        user_id, vulnerability_id, f"Due date changed from {old_date} to {new_date}", "",
        "UPDATE vulnerabilities SET due_date = ? WHERE id = ? AND user_id = ?", new_date,
    )


def add_note(user_id, vulnerability_id, note, source=""):
    """Record progress without changing anything else."""
    get_vulnerability(user_id, vulnerability_id)  # checks that it belongs to the user
    note = workflow.clean_note(note)
    if not note:
        raise workflow.WorkflowError("Write something in the note first.")
    _save(user_id, vulnerability_id, f"Note added {source}".strip(), note)


def tracked_cve_ids(user_id):
    """Return the set of CVE IDs the user already tracks."""
    rows = get_db().execute(
        "SELECT cve_id FROM vulnerabilities WHERE user_id = ?", (user_id,)
    )
    return {row["cve_id"] for row in rows}


def _with_calculated(row):
    """Turn a database row into a dict and add what depends on today's date."""
    return {
        **row,
        "overdue": workflow.is_overdue(row["status"], row["due_date"]),
        "priority": priority.prioritize(row),
    }


def _sort_key(vulnerability):
    """Highest priority first, then nearest deadline. Finished work goes last."""
    ranking = vulnerability["priority"]
    score = ranking["score"] if ranking else -1
    return (-score, vulnerability["due_date"], vulnerability["id"])


def _save(user_id, vulnerability_id, action, note, update_sql=None, new_value=None):
    """Apply a change and record it in the history as one transaction.

    "with db" saves both or, if anything fails, neither. The history can
    therefore never disagree with the vulnerability itself.
    """
    db = get_db()
    with db:
        if update_sql:
            db.execute(update_sql, (new_value, vulnerability_id, user_id))
        db.execute(
            "INSERT INTO remediation_history (vulnerability_id, action, note) VALUES (?, ?, ?)",
            (vulnerability_id, action, note),
        )
