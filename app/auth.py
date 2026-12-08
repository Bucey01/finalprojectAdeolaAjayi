"""User registration, login, logout, and the login_required decorator."""

import functools
import re
import sqlite3

from flask import (
    Blueprint, flash, g, redirect, render_template, request, session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from app.db import get_db

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{3,30}$")
PASSWORD_MIN_LENGTH = 12
PASSWORD_MAX_LENGTH = 128

# After this many failed logins for one username, further attempts must wait.
MAX_FAILED_LOGINS = 5
LOGIN_WAIT_MINUTES = 15


def validate_registration(username, password, confirm):
    """Return a list of error messages. An empty list means the input is valid."""
    errors = []
    if not USERNAME_PATTERN.match(username):
        errors.append(
            "Username must be 3 to 30 characters: letters, numbers, dots, dashes, or underscores."
        )
    if not PASSWORD_MIN_LENGTH <= len(password) <= PASSWORD_MAX_LENGTH:
        errors.append(
            f"Password must be {PASSWORD_MIN_LENGTH} to {PASSWORD_MAX_LENGTH} characters long."
        )
    if password != confirm:
        errors.append("Passwords do not match.")
    return errors


def is_safe_next_url(target):
    """Only allow redirects to pages on this site, never to another website."""
    return bool(target) and target.startswith("/") and not target.startswith("//") and "\\" not in target


@auth_bp.before_app_request
def load_logged_in_user():
    """Before every request, look up the logged-in user (or None) as g.user."""
    user_id = session.get("user_id")
    g.user = None
    if user_id is not None:
        g.user = get_db().execute(
            "SELECT id, username FROM users WHERE id = ?", (user_id,)
        ).fetchone()


def find_user_id(username):
    """Return the ID of a user, or None. Used outside the website, where nobody logs in."""
    row = get_db().execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
    return row["id"] if row else None


def start_login_attempt(username):
    """Count this attempt. Return False if the username has too many recent failures.

    The attempt is counted before the password is checked, in one SQL statement, so
    many requests sent at the same moment cannot get past the limit. Unknown usernames
    are counted too, so the limit does not reveal which usernames exist.
    """
    if not USERNAME_PATTERN.match(username):
        return True  # no such user can exist, so there is nothing to protect or store
    db = get_db()
    db.execute(
        "DELETE FROM login_attempts WHERE attempted_at <= datetime('now', ?)",
        (f"-{LOGIN_WAIT_MINUTES} minutes",),
    )
    cursor = db.execute(
        "INSERT INTO login_attempts (username) SELECT ?"
        " WHERE (SELECT COUNT(*) FROM login_attempts WHERE username = ?) < ?",
        (username, username, MAX_FAILED_LOGINS),
    )
    db.commit()
    return cursor.rowcount == 1


def clear_login_attempts(username):
    """After a successful login, forget the earlier failures."""
    db = get_db()
    db.execute("DELETE FROM login_attempts WHERE username = ?", (username,))
    db.commit()


def login_required(view):
    """Decorator: send visitors who are not logged in to the login page."""
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            flash("Please log in to view that page.", "info")
            # Only return to pages: a form address such as /import cannot be opened.
            next_url = request.path if request.method == "GET" else None
            return redirect(url_for("auth.login", next=next_url))
        return view(**kwargs)
    return wrapped_view


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("main.dashboard"))

    username = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        errors = validate_registration(username, password, confirm)
        if not errors:
            try:
                db = get_db()
                db.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (username, generate_password_hash(password)),
                )
                db.commit()
            except sqlite3.IntegrityError:  # UNIQUE constraint: name already taken
                errors.append("That username is already taken.")
            else:
                flash("Account created. Please log in.", "success")
                return redirect(url_for("auth.login"))

        for message in errors:
            flash(message, "error")
        return render_template("auth/register.html", username=username), 400

    return render_template("auth/register.html", username=username)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("main.dashboard"))

    username = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not start_login_attempt(username):
            flash(
                f"Too many failed logins. Please wait {LOGIN_WAIT_MINUTES} minutes and try again.",
                "error",
            )
            return render_template("auth/login.html", username=username), 429

        user = get_db().execute(
            "SELECT id, password_hash FROM users WHERE username = ?", (username,)
        ).fetchone()

        # Same message whether the username or the password is wrong, so the
        # form does not reveal which usernames exist.
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid username or password.", "error")
            return render_template("auth/login.html", username=username), 401

        clear_login_attempts(username)

        # Start a fresh session on login (prevents session fixation).
        session.clear()
        session.permanent = True  # expires after PERMANENT_SESSION_LIFETIME
        session["user_id"] = user["id"]
        flash("You are logged in.", "success")

        next_url = request.args.get("next", "")
        return redirect(next_url if is_safe_next_url(next_url) else url_for("main.dashboard"))

    return render_template("auth/login.html", username=username)


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """POST only, with a CSRF token, so another site cannot log the user out."""
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("main.index"))
