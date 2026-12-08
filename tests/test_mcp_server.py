"""Phase 6 tests: the MCP server, called the way an AI assistant calls it."""

import asyncio
import json
import os
import sys
from pathlib import Path

import pytest
from mcp import Client, StdioServerParameters

from app import create_app, vulnerabilities
from app.db import get_db
from mcp_server import create_server
from tests.test_vulnerabilities import make_cve

ROOT = Path(__file__).parent.parent
LOG4SHELL = "CVE-2021-44228"


def run(server, *calls):
    """Connect to a server, call the tools in order, and return the last result."""
    async def session():
        async with Client(server) as client:
            for name, arguments in calls:
                result = await client.call_tool(name, arguments)
            return result
    return asyncio.run(session())


def ok(server, name, **arguments):
    result = run(server, (name, arguments))
    assert not result.is_error, result.content[0].text
    return result.structured_content


def error(server, name, **arguments):
    result = run(server, (name, arguments))
    assert result.is_error
    return result.content[0].text


@pytest.fixture
def app(db_path):
    """User 1 (analyst) tracks two CVEs. User 2 (other) tracks a third."""
    app = create_app("testing", {"DATABASE": db_path, "MCP_USERNAME": "analyst"})
    with app.app_context():
        db = get_db()
        db.execute("INSERT INTO users (username, password_hash) VALUES ('analyst', 'x'), ('other', 'x')")
        db.commit()
        vulnerabilities.add_vulnerability(1, make_cve("CVE-2026-0001", severity="LOW", cvss_score=2.0,
                                                      known_exploited=False))
        vulnerabilities.add_vulnerability(1, make_cve(LOG4SHELL))
        vulnerabilities.add_vulnerability(2, make_cve("CVE-2026-9999"))
    return app


@pytest.fixture
def server(app):
    return create_server(app)


# ---- The tools on offer ----

def test_tools_and_their_parameters(server):
    async def get_tools():
        async with Client(server) as client:
            return (await client.list_tools()).tools
    tools = {tool.name: tool for tool in asyncio.run(get_tools())}
    assert {name: tool.annotations.read_only_hint for name, tool in tools.items()} == {
        "list_vulnerabilities": True, "get_vulnerability": True,
        "update_remediation_status": False, "add_remediation_note": False,
    }
    for tool in tools.values():
        assert tool.description
        assert not [p for p in tool.input_schema["properties"] if "user" in p]  # no way to pick a user


# ---- Reading ----

def test_list_is_in_priority_order(server):
    data = ok(server, "list_vulnerabilities")
    assert data["count"] == 2
    assert [v["cve_id"] for v in data["vulnerabilities"]] == [LOG4SHELL, "CVE-2026-0001"]
    assert data["vulnerabilities"][0]["priority"]["score"] == 80


@pytest.mark.parametrize("filters, count", [
    ({"severity": "LOW"}, 1), ({"status": "Unfinished"}, 2), ({"status": "Resolved"}, 0),
    ({"overdue_only": True}, 0), ({"text": "44228"}, 1),
])
def test_list_filters(server, filters, count):
    assert ok(server, "list_vulnerabilities", **filters)["count"] == count


def test_get_one_vulnerability(server):
    record = ok(server, "get_vulnerability", cve_id=" cve-2021-44228 ")
    assert record["description"] == "Example flaw"
    assert record["history"] == []
    assert "user_id" not in record


# ---- Changing ----

def test_status_change_is_saved_and_marked(app, server):
    record = ok(server, "update_remediation_status", cve_id=LOG4SHELL, new_status="In Progress")
    assert record["status"] == "In Progress"
    with app.app_context():
        history = vulnerabilities.get_history(1, 2)
    assert history[0]["action"] == "Status changed from Open to In Progress by AI assistant"


def test_note_is_saved_and_marked(server):
    record = ok(server, "add_remediation_note", cve_id=LOG4SHELL, note="Asked the vendor")
    assert record["status"] == "Open"
    assert record["history"][0]["action"] == "Note added by AI assistant"
    assert record["history"][0]["note"] == "Asked the vendor"


@pytest.mark.parametrize("tool, arguments, message", [
    ("update_remediation_status", {"new_status": "Resolved", "note": "x"}, "can only move to"),
    ("update_remediation_status", {"new_status": "Accepted Risk"}, "Add a note"),
    ("update_remediation_status", {"new_status": "Deleted"}, "Input should be"),
    ("add_remediation_note", {"note": "  "}, "Write something"),
    ("add_remediation_note", {"note": "x" * 2001}, "at most 2000"),
])
def test_website_rules_also_apply_here(server, tool, arguments, message):
    assert message in error(server, tool, cve_id=LOG4SHELL, **arguments)
    record = ok(server, "get_vulnerability", cve_id=LOG4SHELL)
    assert (record["status"], record["history"]) == ("Open", [])


# ---- Access and errors ----

@pytest.mark.parametrize("tool, arguments", [
    ("get_vulnerability", {}),
    ("update_remediation_status", {"new_status": "In Progress"}),
    ("add_remediation_note", {"note": "x"}),
])
def test_other_users_records_are_out_of_reach(app, server, tool, arguments):
    assert "not in the tracked" in error(server, tool, cve_id="CVE-2026-9999", **arguments)
    with app.app_context():
        assert vulnerabilities.get_vulnerability(2, 3)["status"] == "Open"
        assert vulnerabilities.get_history(2, 3) == []


def test_invalid_cve_id(server):
    assert "valid CVE ID" in error(server, "get_vulnerability", cve_id="log4j")


@pytest.mark.parametrize("username", ["", "nobody"])
def test_username_must_be_configured(app, server, username):
    app.config["MCP_USERNAME"] = username
    assert "Set MCP_USERNAME" in error(server, "list_vulnerabilities")


def test_unexpected_errors_do_not_leak_details(server, monkeypatch):
    def crash(*args, **kwargs):
        raise RuntimeError("secret internal detail")
    monkeypatch.setattr("app.vulnerabilities.list_vulnerabilities", crash)
    assert "secret internal detail" not in error(server, "list_vulnerabilities")


# ---- The real thing ----

def test_server_runs_as_configured_in_mcp_json(app, db_path):
    """Start the server as a separate process, the way Claude Code does."""
    config = json.loads((ROOT / ".mcp.json").read_text())["mcpServers"]["vulntrack"]
    assert config["command"] == "venv/bin/python"
    process = StdioServerParameters(
        command=sys.executable, args=config["args"], cwd=ROOT,
        env={**os.environ, "DATABASE_PATH": db_path, "MCP_USERNAME": "analyst", "FLASK_CONFIG": "testing"},
    )
    assert ok(process, "list_vulnerabilities")["count"] == 2
