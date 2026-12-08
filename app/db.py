"""SQLite database access using Python's built-in sqlite3 module.

One connection is opened per request (stored on flask.g) and closed when the
request ends. All queries elsewhere use ? placeholders, never string
formatting, so user input cannot change the SQL (prevents SQL injection).
"""

import os
import sqlite3
from datetime import date

import click
from flask import current_app, g
from flask.cli import with_appcontext

from app import workflow


def get_db():
    """Return this request's database connection, opening it if needed."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row  # rows behave like dicts: row["username"]
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(error=None):
    """Close the connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the tables from schema.sql. Existing tables and data are kept."""
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf-8"))
    upgrade_db(db)
    db.commit()


def upgrade_db(db):
    """Add the Phase 4 columns to a database created in Phase 3.

    CREATE TABLE IF NOT EXISTS skips a table that already exists, so new
    columns must be added separately. On an up-to-date database this does nothing.
    """
    columns = {row["name"] for row in db.execute("PRAGMA table_info(vulnerabilities)")}
    if "status" not in columns:
        db.execute(
            "ALTER TABLE vulnerabilities ADD COLUMN status TEXT NOT NULL DEFAULT 'Open' CHECK"
            " (status IN ('Open', 'In Progress', 'Mitigated', 'Resolved', 'Accepted Risk'))"
        )
    if "due_date" not in columns:
        db.execute("ALTER TABLE vulnerabilities ADD COLUMN due_date TEXT")

    # Give older records the deadline they would have received on import.
    for row in db.execute("SELECT * FROM vulnerabilities WHERE due_date IS NULL").fetchall():
        imported = date.fromisoformat(row["imported_at"][:10])
        due_date = workflow.default_due_date(row["severity"], row["known_exploited"], imported)
        db.execute("UPDATE vulnerabilities SET due_date = ? WHERE id = ?", (due_date, row["id"]))


@click.command("init-db")
@with_appcontext
def init_db_command():
    """Command line: flask --app run.py init-db"""
    init_db()
    click.echo(f"Database ready at {current_app.config['DATABASE']}")


def init_app(app):
    """Register database setup with the app and make sure the tables exist."""
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    with app.app_context():
        init_db()
