# MCP Server Verification

Manual test of the `vulntrack` MCP server in a real Claude Code conversation. The
automated tests are in `tests/test_mcp_server.py`.

- **Performed by:** Adeola Ajayi, on a Mac
- **Date:** 2026-12-08
- **Version tested:** commit `c681ab4`, Claude Code 2.1.322
- **Automated tests on the same computer:** 206 passed
- **Data:** the test account `testuser1`. The CVE is real, but **the remediation was
  simulated**. No real system was checked or patched.

| # | Check | Result | Status |
|---|-------|--------|--------|
| 1 | Connect to the server | `vulntrack` connected with four tools | ✅ Passed |
| 2 | List unfinished vulnerabilities | CVE-2024-3094 was returned | ✅ Passed |
| 3 | Move CVE-2024-3094 from Open straight to Resolved | Refused by the workflow rules | ✅ Passed |
| 4 | Move it from Open to In Progress with the note "simulated check of xz versions" | Status changed | ✅ Passed |
| 5 | Open the CVE in the browser | The new status and "Status changed from Open to In Progress by AI assistant" are shown | ✅ Passed |

Screenshots were captured as evidence. They are not stored in this repository.

**What this shows:** the assistant and the website work with the same records and the same
rules, and a change made by the assistant can be recognized in the history.

## Failed test: a note was saved without approval (2026-12-08)

- **Performed by:** Adeola Ajayi, on a Mac
- **Request:** add a note to CVE-2024-3094
- **Expected:** Claude shows the proposed note and waits for approval
- **Actual:** ❌ **Failed.** Claude called the MCP tools at once and saved the note. The
  history shows "Note added by AI assistant" at 2026-12-08 19:56:00 UTC. The status (In
  Progress) and the due date did not change.

### Cause

| Question | Finding |
|----------|---------|
| Were the approval instructions installed? | **No.** They were in the Phase 7 version of `SKILL.md`, which had not been committed or pushed. The newest version on GitHub was `c681ab4`, without them. |
| Was the Agent Skill still active? | Not known, and it would not have helped: that version had no approval step. Claude Code keeps a skill's text in the conversation after it is used, but the text is only guidance and cannot block a tool call. |
| Did auto mode contribute? | Very likely. Adeola Ajayi confirmed that it was on. In auto mode a classifier reviews most tool calls instead of the user, and a note that the user asked for is not suspicious. |
| Did the MCP server enforce approval? | **No. This is the root cause.** The tools saved at once. The README relied on Claude Code asking first, which depends on its permission mode. |

### Safeguard

The server now asks the user itself, with an MCP feature called *elicitation*. Before a
change it sends the exact CVE, status, and note to Claude Code, which shows them in a
form. Nothing is saved unless the user chooses yes and accepts. The assistant cannot
fill in the answer through the tool's arguments, and if the form cannot be shown, the
change is refused.

### Checks after the change

| Check | Result |
|-------|--------|
| Automated tests: approve, choose no, decline, cancel, forged approval, no way to ask | ✅ Passed |
| Claude Code 2.1.339 in **auto mode**, run by Claude Code on the Dev Box with a sample database: the form appeared with the exact note, and nothing was saved while it waited | ✅ Passed |
| Same session: the form was declined | ✅ Nothing saved |
| Same session: the same note requested again after declining | Auto mode blocked the call before the form appeared. Nothing was saved. |
| Retest by Adeola Ajayi on the Mac, including approving a change | ⏳ Pending |

**Remaining limits:** a user can set up a Claude Code hook that answers such forms
automatically. An assistant that may run shell commands could also open the database file
directly, without this server. `SKILL.md` forbids that, but the server cannot prevent it.

**Lesson:** instructions guide an assistant, but a safeguard has to be in code.
