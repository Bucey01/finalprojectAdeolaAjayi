"""Page routes and the health-check endpoint."""

from flask import Blueprint, jsonify, render_template

from app.auth import login_required

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Homepage: what the dashboard does."""
    return render_template("index.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    """Dashboard with placeholder statistics. Real data arrives in later phases."""
    severity_cards = ["Critical", "High", "Medium", "Low"]
    status_cards = ["Open", "In Progress", "Mitigated / Resolved", "Accepted Risk"]
    return render_template(
        "dashboard.html", severity_cards=severity_cards, status_cards=status_cards
    )


@main_bp.route("/health")
def health():
    """Health check for monitoring: returns JSON when the app is running."""
    return jsonify(status="ok", service="vulnerability-dashboard"), 200
