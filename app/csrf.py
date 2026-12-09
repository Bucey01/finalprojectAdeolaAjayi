"""CSRF (cross-site request forgery) protection.

Each session gets a random secret token. Every form includes it in a hidden
field, and every POST request must send it back. Another website can make a
user's browser send a POST here, but it cannot read the token, so its forged
request is rejected with 400 Bad Request.
"""

import hmac
import secrets

from flask import abort, request, session

TOKEN_KEY = "_csrf_token"


def generate_csrf_token():
    """Return this session's token, creating one if needed. Used in templates."""
    if TOKEN_KEY not in session:
        session[TOKEN_KEY] = secrets.token_urlsafe(32)
    return session[TOKEN_KEY]


def check_csrf_token():
    """Before every request: reject a POST whose token is missing or wrong."""
    if request.method != "POST":
        return
    expected = session.get(TOKEN_KEY)
    submitted = request.form.get("csrf_token", "")
    # compare_digest takes the same time whether or not the tokens match
    if not expected or not hmac.compare_digest(expected.encode(), submitted.encode()):
        abort(400, description="Missing or invalid CSRF token.")


def init_app(app):
    app.before_request(check_csrf_token)
    app.jinja_env.globals["csrf_token"] = generate_csrf_token
