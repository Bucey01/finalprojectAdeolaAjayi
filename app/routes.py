"""Page routes and the health-check endpoint."""

from flask import Blueprint, g, jsonify, render_template

from app.auth import login_required
from app.vulnerabilities import get_summary
from app.workflow import UNFINISHED

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Homepage: what the dashboard does."""
    return render_template("index.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    """Counts by severity and status, overdue work, and what to fix first."""
    return render_template(
        "dashboard.html", summary=get_summary(g.user["id"]), UNFINISHED=UNFINISHED
    )


@main_bp.route("/health")
def health():
    """Health check for monitoring: returns JSON when the app is running."""
    return jsonify(status="ok", service="vulnerability-dashboard"), 200
