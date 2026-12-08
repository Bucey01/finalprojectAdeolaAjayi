"""Command that prints a user's records as JSON. The Agent Skill reads this.

    flask --app run.py export-vulnerabilities USERNAME

It only reads. Anyone who can run it already has access to the database file,
so it does not ask for a password.
"""

import json

import click
from flask.cli import with_appcontext

from app import workflow
from app.auth import find_user_id
from app.vulnerabilities import get_history, list_vulnerabilities


@click.command("export-vulnerabilities")
@click.argument("username")
@with_appcontext
def export_command(username):
    """Print USERNAME's vulnerabilities, priorities, and history as JSON."""
    user_id = find_user_id(username)
    if user_id is None:
        raise click.ClickException(f"There is no user named {username}.")
    records = []
    for record in list_vulnerabilities(user_id):
        del record["user_id"]
        history = [
            {"when": h["created_at"], "action": h["action"], "note": h["note"]}
            for h in get_history(user_id, record["id"])
        ]
        records.append({**record, "history": history})
    click.echo(json.dumps(
        {"today": workflow.today().isoformat(), "vulnerabilities": records}, indent=2
    ))
