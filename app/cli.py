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
from app.vulnerabilities import get_full_record, list_vulnerabilities


@click.command("export-vulnerabilities")
@click.argument("username")
@with_appcontext
def export_command(username):
    """Print USERNAME's vulnerabilities, priorities, and history as JSON."""
    user_id = find_user_id(username)
    if user_id is None:
        raise click.ClickException(f"There is no user named {username}.")
    records = [get_full_record(user_id, v["id"]) for v in list_vulnerabilities(user_id)]
    click.echo(json.dumps(
        {"today": workflow.today().isoformat(), "vulnerabilities": records}, indent=2
    ))
