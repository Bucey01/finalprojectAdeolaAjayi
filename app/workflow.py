"""The remediation rules: statuses, allowed moves, deadlines, and overdue checks.

This file has no web or database code. Everything that changes a vulnerability
goes through these rules, so they are the same wherever a change comes from.
"""

from datetime import date, datetime, timedelta, timezone

# Each status and the statuses it may move to next.
TRANSITIONS = {
    "Open": ["In Progress", "Accepted Risk"],
    "In Progress": ["Mitigated", "Resolved", "Accepted Risk", "Open"],
    "Mitigated": ["Resolved", "In Progress"],  # a workaround is in place, the real fix is not
    "Resolved": ["In Progress"],               # reopened: the fix did not work
    "Accepted Risk": ["In Progress"],          # the decision was changed
}
STATUSES = list(TRANSITIONS)

SEVERITIES = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "NONE", "UNKNOWN"]

# No more work is planned, so these can never be overdue. "Mitigated" is not
# here on purpose: the permanent fix is still due.
CLOSED_STATUSES = ["Resolved", "Accepted Risk"]
UNFINISHED = "Unfinished"  # a list filter: every status that is not closed

# Moving to one of these needs a note that explains what was done, or why.
NOTE_REQUIRED = ["Mitigated", "Resolved", "Accepted Risk"]
MAX_NOTE_LENGTH = 2000

# Days allowed to fix a vulnerability, counted from the import date.
DEADLINE_DAYS = {"CRITICAL": 15, "HIGH": 30, "MEDIUM": 90, "LOW": 180, "NONE": 180}
UNKNOWN_DEADLINE_DAYS = 30     # no score yet: treat it like HIGH until we know more
EXPLOITED_DEADLINE_DAYS = 14   # attackers already use it, so severity does not matter


class WorkflowError(Exception):
    """A change breaks a rule. The message is written for the user."""


def today():
    """Today's date in UTC, the same time zone the database uses."""
    return datetime.now(timezone.utc).date()


def default_due_date(severity, known_exploited, start=None):
    """Return the deadline (YYYY-MM-DD) for a newly tracked vulnerability."""
    if known_exploited:
        days = EXPLOITED_DEADLINE_DAYS
    else:
        days = DEADLINE_DAYS.get(severity, UNKNOWN_DEADLINE_DAYS)
    return ((start or today()) + timedelta(days=days)).isoformat()


def is_overdue(status, due_date):
    """True if the deadline has passed and the work is not finished."""
    # YYYY-MM-DD dates sort correctly as text. Due today is not overdue yet.
    return status not in CLOSED_STATUSES and due_date < today().isoformat()


def check_status_change(old_status, new_status, note):
    """Raise WorkflowError unless this move is allowed."""
    if new_status not in TRANSITIONS[old_status]:
        allowed = ", ".join(TRANSITIONS[old_status])
        raise WorkflowError(f"A vulnerability that is {old_status} can only move to: {allowed}.")
    if new_status in NOTE_REQUIRED and not note:
        raise WorkflowError(f"Add a note that explains the change to {new_status}.")


def clean_note(text, required=False):
    """Tidy a note and check its length. An empty note is allowed unless required."""
    note = text.replace("\r\n", "\n").strip()  # browsers send line breaks as \r\n
    if len(note) > MAX_NOTE_LENGTH:
        raise WorkflowError(f"A note can have at most {MAX_NOTE_LENGTH} characters.")
    if required and not note:
        raise WorkflowError("Write something in the note first.")
    return note


def parse_due_date(text):
    """Check a date typed by the user and return it as YYYY-MM-DD."""
    try:
        return date.fromisoformat(text.strip()).isoformat()
    except ValueError:
        raise WorkflowError("Enter a valid due date (YYYY-MM-DD).") from None
