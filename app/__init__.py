"""Cybersecurity Vulnerability Tracking Dashboard: Flask application package."""

import os

from flask import Flask

from app.config import config_by_name


def create_app(config_name=None, overrides=None):
    """Application factory: build and return a configured Flask app.

    config_name is "development", "testing", or "production". When it is not
    given, the FLASK_CONFIG environment variable decides (default: development).
    overrides is an optional dict of settings; tests use it to point DATABASE
    at a temporary file.
    """
    config_name = config_name or os.environ.get("FLASK_CONFIG", "development")
    if config_name not in config_by_name:
        raise ValueError(f"Unknown configuration: {config_name!r}")

    config_class = config_by_name[config_name]
    config_class.validate()  # production refuses to start without a real secret key

    app = Flask(__name__)
    app.config.from_object(config_class)
    if overrides:
        app.config.update(overrides)

    from app import csrf, db
    from app.auth import auth_bp
    from app.cli import export_command
    from app.errors import register_error_handlers
    from app.routes import main_bp
    from app.vulnerability_routes import vulnerabilities_bp

    db.init_app(app)    # open/close connections, create tables if missing
    csrf.init_app(app)  # every POST must carry a valid CSRF token

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(vulnerabilities_bp)
    register_error_handlers(app)
    app.cli.add_command(export_command)

    @app.after_request
    def set_security_headers(response):
        """Add basic browser security headers to every response."""
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        if app.config["STRICT_TRANSPORT_SECURITY"]:
            response.headers["Strict-Transport-Security"] = app.config["STRICT_TRANSPORT_SECURITY"]
        return response

    return app
