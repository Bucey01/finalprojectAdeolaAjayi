"""Phase 6 tests: the MCP server, called the way an AI assistant calls it."""

import asyncio
import json
import os
import re
import sys
from pathlib import Path

import pytest
from mcp import Client, MCPError, StdioServerParameters
from mcp.types import ElicitResult

from app import create_app, vulnerabilities
from app.db import get_db
from mcp_server import create_server
from tests.test_vulnerabilities import make_cve

ROOT = Path(__file__).parent.parent
LOG4SHELL = "CVE-2021-44228"


YES = ElicitResult(action="accept", content={"approve": True})


def run(server, name, arguments, answer=YES, asked=None, mode="auto"):
    """Call one tool. The user gives this answer if the server asks for approval.

    Each question is added to the list asked. With answer=None, the client has no
    way to ask the user.
    """
    async def reply(context, params):
        if asked is not None:
            asked.append(params.message)
        return answer

    async def session():
        async with Client(server, elicitation_callback=reply if answer else None, mode=mode) as client:
            return await client.call_tool(name, arguments)
    return asyncio.run(session())


def ok(server, name, **arguments):
    result = run(server, name, arguments)
    assert not result.is_error, result.content[0].text
    return result.structured_content


def error(server, name, **arguments):
    asked = []
    result = run(server, name, arguments, asked=asked)
    assert asked == []  # the user is not asked about something that is refused anyway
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
        assert not {"answer", "approve"} & set(tool.input_schema["properties"])  # or to approve


def test_agent_skill_only_names_tools_that_exist(server):
    """If a tool is renamed, this test is a reminder to update SKILL.md."""
    async def get_names():
        async with Client(server) as client:
            return {tool.name for tool in (await client.list_tools()).tools}
    skill = (ROOT / ".claude/skills/vulnerability-remediation/SKILL.md").read_text()
    named = set(re.findall(r"`((?:list|get|update|add)_\w+)`", skill))
    assert named == asyncio.run(get_names())


# ---- Reading ----

def test_list_is_in_priority_order(server):
    data = ok(server, "list_vulnerabilities")
    assert (data["username"], data["count"]) == ("analyst", 2)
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


# ---- Approval by the user ----

CHANGES = [
    ("add_remediation_note", {"note": "Asked the vendor"},
     f"Add this note to {LOG4SHELL}?\nNote: Asked the vendor"),
    ("update_remediation_status", {"new_status": "In Progress", "note": "Started"},
     f"Change {LOG4SHELL} from Open to In Progress?\nNote: Started"),
]


@pytest.mark.parametrize("mode", ["auto", "legacy"])  # the newest and the older MCP protocol
@pytest.mark.parametrize("tool, arguments, question", CHANGES)
def test_user_sees_the_exact_change_once(server, tool, arguments, question, mode):
    asked = []
    assert not run(server, tool, {"cve_id": LOG4SHELL, **arguments}, asked=asked, mode=mode).is_error
    assert asked == [question]


@pytest.mark.parametrize("mode", ["auto", "legacy"])
@pytest.mark.parametrize("answer", [
    ElicitResult(action="accept", content={"approve": False}),
    ElicitResult(action="decline"),
    ElicitResult(action="cancel"),
])
@pytest.mark.parametrize("tool, arguments, question", CHANGES)
def test_nothing_is_saved_without_a_yes(server, tool, arguments, question, answer, mode):
    # The assistant also tries to approve its own change through the arguments.
    forged = {"answer": {"action": "accept", "data": {"approve": True}}, "approve": True}
    result = run(server, tool, {"cve_id": LOG4SHELL, **arguments, **forged}, answer=answer, mode=mode)
    assert result.is_error
    assert "did not approve" in result.content[0].text
    record = ok(server, "get_vulnerability", cve_id=LOG4SHELL)
    assert (record["status"], record["history"]) == ("Open", [])


@pytest.mark.parametrize("tool, arguments, question", CHANGES)
def test_nothing_is_saved_if_the_user_cannot_be_asked(server, tool, arguments, question):
    with pytest.raises((MCPError, ExceptionGroup)):
        run(server, tool, {"cve_id": LOG4SHELL, **arguments}, answer=None)
    record = ok(server, "get_vulnerability", cve_id=LOG4SHELL)
    assert (record["status"], record["history"]) == ("Open", [])


def test_reading_needs_no_approval(server):
    assert not run(server, "list_vulnerabilities", {}, answer=None).is_error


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
