"""Cybersecurity Vulnerability Tracking Dashboard: Flask application package."""

import os

from flask import Flask

from app.config import config_by_name


def create_app(config_name=None):
    """Application factory: build and return a configured Flask app.

    config_name is "development", "testing", or "production". When it is not
    given, the FLASK_CONFIG environment variable decides (default: development).
    """
    config_name = config_name or os.environ.get("FLASK_CONFIG", "development")
    if config_name not in config_by_name:
        raise ValueError(f"Unknown configuration: {config_name!r}")

    config_class = config_by_name[config_name]
    config_class.validate()  # production refuses to start without a real secret key

    app = Flask(__name__)
    app.config.from_object(config_class)

    from app.routes import main_bp
    from app.errors import register_error_handlers

    app.register_blueprint(main_bp)
    register_error_handlers(app)

    @app.after_request
    def set_security_headers(response):
        """Add basic browser security headers to every response."""
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        return response

    return app
