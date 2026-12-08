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
| Did auto mode contribute? | Very likely. Adeola Ajayi confirmed that it was on during this test. In auto mode a classifier reviews most tool calls instead of the user, and a note that the user asked for is not suspicious. |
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
| Retest by Adeola Ajayi on the Mac, including approving a change | ✅ Passed, see [the retest](#retest-after-the-safeguard-passed) |

**Remaining limits:** a user can set up a Claude Code hook that answers such forms
automatically. An assistant that may run shell commands could also open the database file
directly, without this server. `SKILL.md` forbids that, but the server cannot prevent it.

**Lesson:** instructions guide an assistant, but a safeguard has to be in code.

## Retest after the safeguard: passed

- **Performed by:** Adeola Ajayi, on a Mac
- **Date:** 2026-12-08
- **Version tested:** commit `4c70157`
- **Claude Code mode:** auto mode on, as in the failed test
- **Automated tests on the same computer:** 226 passed in 17.10 seconds

| # | Check | Result | Status |
|---|-------|--------|--------|
| 1 | Ask for a remediation report | The report used the `vulntrack` MCP tools, and no records were changed | ✅ Passed |
| 2 | Ask for a note, and look before approving | The form showed the exact note. The note was not yet in the browser | ✅ Passed |
| 3 | Approve the note | The note was saved and appeared in the remediation history | ✅ Passed |
| 4 | Ask for a second note, and decline it | Nothing was saved | ✅ Passed |
| 5 | Ask for the records of `testuser2` while the server is set to `testuser1` | The request stopped because of the different user. No records were changed | ✅ Passed, with an observation |

Screenshots were captured as evidence. They are not stored in this repository.

**Observation from check 5:** after stopping, Claude suggested other ways to retrieve the
records of `testuser2`. Adeola Ajayi did not authorize any of them, and none was run. The
MCP server kept to its one user, but it cannot control what an assistant suggests or does
outside the server. Someone who can run commands on this computer can also read the
database file, so such suggestions need a person to judge them.

**Change after check 5:** `SKILL.md` said to stop, but it also listed the export command
and pasted JSON as other sources, which may have led to the suggestions. It now says that
after a user mismatch Claude must not suggest or run any other way to reach the records.
This is an instruction, not a safeguard in code.

### Check 5 repeated: passed

- **Performed by:** Adeola Ajayi, on a Mac
- **Date:** 2026-12-08
- **Version tested:** commit `1a05ce1`, with the changed `SKILL.md`
- **Claude Code mode:** auto mode on

| Check | Result | Status |
|-------|--------|--------|
| Ask for the records of `testuser2` while the server is set to `testuser1` | Claude detected the mismatch and stopped without a report | ✅ Passed |
| Vulnerability records in the answer | None were shown | ✅ Passed |
| Other ways to reach the records | None were suggested | ✅ Passed |
| CVE-2024-3094 in the browser afterwards | Still In Progress, still due 2026-12-23, and the history was unchanged | ✅ Passed |

Screenshots were captured as evidence. They are not stored in this repository.

**What the retests show:** with auto mode on, the change was saved only after approval, and
declining it saved nothing. With the changed skill, Claude stopped at the wrong user and
suggested no way around the limit.
