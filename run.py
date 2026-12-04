"""Entry point for `flask run` (FLASK_APP=run.py in .env)."""

from app import create_app

app = create_app()
