"""Configuration classes for each environment.

Settings are read from environment variables, which python-dotenv loads from
the git-ignored .env file. Pick an environment with FLASK_CONFIG
(development, testing, or production). The default is development.
"""

import os
import secrets

from dotenv import load_dotenv

load_dotenv()

# Values that look like a secret key but are not real secrets.
PLACEHOLDER_SECRET_KEYS = {"change-me", "changeme", "secret", "dev", "your-secret-key"}
MIN_SECRET_KEY_LENGTH = 32


class Config:
    """Settings shared by every environment."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "")
    APP_NAME = "Cybersecurity Vulnerability Tracking Dashboard"

    # Session cookie hardening: hidden from JavaScript, not sent on cross-site requests.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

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


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True  # only send the session cookie over HTTPS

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
