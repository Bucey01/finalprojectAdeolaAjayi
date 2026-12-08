"""Configuration classes for each environment.

Settings are read from environment variables, which python-dotenv loads from
the git-ignored .env file. Pick an environment with FLASK_CONFIG
(development, testing, or production). The default is development.
"""

import os
import secrets
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Values that look like a secret key but are not real secrets.
PLACEHOLDER_SECRET_KEYS = {"change-me", "changeme", "secret", "dev", "your-secret-key"}
MIN_SECRET_KEY_LENGTH = 32


class Config:
    """Settings shared by every environment."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "")
    APP_NAME = "Cybersecurity Vulnerability Tracking Dashboard"

    # SQLite file. A relative DATABASE_PATH is relative to the project folder.
    # The default lives in instance/, which Git ignores.
    DATABASE = os.path.join(
        PROJECT_ROOT, os.environ.get("DATABASE_PATH") or "instance/vuln_tracker.db"
    )

    # NVD API. The key is optional; it raises the limit from 5 to 50 requests per 30 seconds.
    NVD_API_KEY = os.environ.get("NVD_API_KEY", "")
    NVD_API_URL = (
        os.environ.get("NVD_API_URL") or "https://services.nvd.nist.gov/rest/json/cves/2.0"
    )

    # The user whose records the MCP server may read and change (see mcp_server.py).
    MCP_USERNAME = os.environ.get("MCP_USERNAME", "")

    # Logged-in sessions expire after 2 hours.
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)

    # Session cookie hardening: hidden from JavaScript, not sent on cross-site requests.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Only production sends this header, because local development uses plain HTTP.
    STRICT_TRANSPORT_SECURITY = ""

    @classmethod
    def validate(cls):
        """Check settings before the app starts. Subclasses add their own checks."""


class DevelopmentConfig(Config):
    DEBUG = True
    # Without a SECRET_KEY in .env, use a random key for this run only.
    # Sessions then reset when the server restarts, which is fine for development.
    SECRET_KEY = Config.SECRET_KEY or secrets.token_hex(32)


class TestingConfig(Config):
    TESTING = True
    SECRET_KEY = "testing-only-key-not-used-anywhere-else"
    NVD_API_KEY = ""  # tests never use a real key


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True  # only send the session cookie over HTTPS
    STRICT_TRANSPORT_SECURITY = "max-age=31536000"  # browsers use only HTTPS for one year

    @classmethod
    def validate(cls):
        key = cls.SECRET_KEY
        if not key:
            raise RuntimeError("SECRET_KEY is not set. Production needs a real secret key in .env.")
        if key.lower() in PLACEHOLDER_SECRET_KEYS:
            raise RuntimeError("SECRET_KEY is still a placeholder value. Generate a real one.")
        if len(key) < MIN_SECRET_KEY_LENGTH:
            raise RuntimeError(
                f"SECRET_KEY must be at least {MIN_SECRET_KEY_LENGTH} characters long."
            )


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
