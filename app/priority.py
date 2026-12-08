"""The prioritization model: which vulnerability should be fixed first?

CVSS alone says how bad a flaw could be, not how urgent it is for us. This
model adds points for three things and subtracts some for a workaround:

    Severity    CVSS score x 5                    up to 50 points
    Exploited   attackers already use it (CISA)         30 points
    Deadline    overdue 20, due within 7 days 10  up to 20 points
    Mitigated   a workaround is in place               -20 points

The result is a number from 0 to 100, always with the reasons behind it, so
that a person can check the ranking. There is no web or database code here.
"""

from datetime import timedelta

from app import workflow

POINTS_PER_CVSS = 5
UNKNOWN_CVSS = 7.0  # no score yet: count it as the lowest "High" score
EXPLOITED_POINTS = 30
OVERDUE_POINTS = 20
DUE_SOON_POINTS = 10
DUE_SOON_DAYS = 7
MITIGATED_POINTS = -20

# The lowest score for each level, from most to least urgent.
LEVELS = [(70, "Urgent"), (45, "High"), (25, "Medium"), (0, "Low")]


def prioritize(vulnerability):
    """Return {"score", "level", "reasons"}, or None if the work is finished."""
    status, due_date = vulnerability["status"], vulnerability["due_date"]
    if status in workflow.CLOSED_STATUSES:
        return None

    cvss = vulnerability["cvss_score"]
    if cvss is None:
        reasons = [("No CVSS score yet, counted as 7.0", round(UNKNOWN_CVSS * POINTS_PER_CVSS))]
    else:
        reasons = [(f"CVSS score {cvss}", round(cvss * POINTS_PER_CVSS))]

    if vulnerability["known_exploited"]:
        reasons.append(("Known to be exploited in real attacks", EXPLOITED_POINTS))

    if workflow.is_overdue(status, due_date):
        reasons.append(("Overdue", OVERDUE_POINTS))
    elif due_date <= (workflow.today() + timedelta(days=DUE_SOON_DAYS)).isoformat():
        reasons.append((f"Due within {DUE_SOON_DAYS} days", DUE_SOON_POINTS))

    if status == "Mitigated":
        reasons.append(("A workaround is in place", MITIGATED_POINTS))

    score = max(0, sum(points for _, points in reasons))
    level = next(name for minimum, name in LEVELS if score >= minimum)
    return {"score": score, "level": level, "reasons": reasons}
