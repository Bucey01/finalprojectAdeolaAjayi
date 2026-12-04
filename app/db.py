"""SQLite database access using Python's built-in sqlite3 module.

One connection is opened per request (stored on flask.g) and closed when the
request ends. All queries elsewhere use ? placeholders, never string
formatting, so user input cannot change the SQL (prevents SQL injection).
"""

import os
import sqlite3

import click
from flask import current_app, g
from flask.cli import with_appcontext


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
    db.commit()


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
