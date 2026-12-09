# Agent Skill Usage Log

How the `vulnerability-remediation` Agent Skill
([SKILL.md](../.claude/skills/vulnerability-remediation/SKILL.md)) was used during
development. Each entry records the task, the steps used, the outcome, and what
changed because of it.

| # | Date | Task | Steps used | Outcome | Change it led to |
|---|------|------|------------|---------|------------------|
| 1 | 2026-12-08 | Check the new prioritization model and the skill itself on sample records | Review, prioritize, report | The ranking was sensible. The review rule for overdue work missed the most urgent record. | Corrected the rule in `SKILL.md` |
| 2 | 2026-12-08 | Draft a report for `testuser1`, a test account with simulated remediation | Review, prioritize, report | The first attempt stopped correctly because the account was on another computer. With exported data, the report was completed and found weak notes. | Explained separate databases and added two note checks to `SKILL.md` |
| 3 | 2026-12-09 | Final check of the finished skill with the MCP server, for `testuser1` | Review, prioritize, report | The report read the data through the MCP server, matched the records in the browser, and changed nothing. | None needed |

## Use 1: first run on sample records

**Who ran it:** Claude Code, in the development session that wrote the skill, by
following `SKILL.md` step by step.

**Data:** five real CVEs fetched from NVD into a temporary database. Their
statuses, notes, and one due date were made up for the test. They do not describe
real systems.

**What was learned**

- **Skill:** the first version looked for overdue records with an *empty* history.
  CVE-2021-44228 was overdue and nobody had started, but changing its due date had
  added a history entry, so the rule missed it. The rule now looks for records
  that are overdue and still Open.
- **Prioritization model:** CVE-2014-0160 (CVSS 7.5, known exploited) ranked above
  CVE-2024-3094 (CVSS 10.0, not on CISA's exploited list). This is what the model
  is meant to do. No change was needed.

**Report it produced, after the correction**

> # Remediation report: 2026-12-08
>
> **Summary:** Five vulnerabilities are tracked. Three are unfinished, and one of
> them is overdue. The most important action is to start on CVE-2021-44228
> (Log4Shell), which attackers already use and which is a week late.
>
> ## Fix first
>
> | Rank | CVE | Priority | Status | Due | Why |
> |------|-----|----------|--------|-----|-----|
> | 1 | CVE-2021-44228 | 100, Urgent | Open | 2026-12-01 | Highest CVSS score, known exploited, and overdue |
> | 2 | CVE-2014-0160 | 68, High | In Progress | 2026-12-22 | Known exploited |
> | 3 | CVE-2024-3094 | 50, High | Open | 2026-12-23 | Highest CVSS score, but not listed as exploited |
>
> ## Overdue
>
> - CVE-2021-44228: 7 days late.
>
> ## Records to check
>
> - CVE-2021-44228 is overdue and still Open, so nobody has started.
> - CVE-2014-0160 is In Progress but has no notes about the work.
> - CVE-2023-44487 is an Accepted Risk but known to be exploited. The reason given is
>   "No public HTTP/2 service". Confirm that this is still true.
> - CVE-2022-3602 was resolved with only the note "done", which does not show how the
>   fix was confirmed.
>
> ## Finished
>
> - CVE-2022-3602 (Resolved) and CVE-2023-44487 (Accepted Risk).
>
> ## Recommended next actions
>
> 1. CVE-2021-44228: start now. The description says that the vulnerable feature was
>    removed completely in Log4j 2.16.0. Check Apache's advisory for the version to
>    install.
> 2. CVE-2014-0160: add a note on progress. The description names OpenSSL 1.0.1g as the
>    first fixed 1.0.1 version.
> 3. CVE-2024-3094: find out whether any system uses xz 5.6.0 or later, and check the
>    vendor's advisory.
> 4. CVE-2022-3602: record the installed OpenSSL version. The fix is in 3.0.7.

## Use 2: report for a test account

**Who ran it:** Adeola Ajayi, with `/vulnerability-remediation` in Claude Code on the
Dev Box.

**Data:** three real CVEs that I tracked through the website on my Mac. **All
remediation was simulated for testing.** The notes that mention patches and
verification do not describe work on real systems.

**What happened**

1. **First attempt: unsuccessful.** The export command answered "There is no user named
   testuser1." The account was in the database on my Mac, and the Dev Box has a
   separate one. The skill stopped and did not invent a report, as its instructions
   require.
2. **Second attempt: successful.** I ran the export command on my Mac and pasted the JSON
   into Claude Code. The skill did not read the database itself this time. It completed
   all three steps.

**What was learned**

- **Separate databases:** the skill did not explain why a user might be missing.
  `SKILL.md` now does, and says how to continue with pasted JSON.
- **Repeated note:** CVE-2014-0160 had the same "remediation completed" note for In
  Progress and for Resolved, so its history did not show what was done in between.
- **No proof in closing notes:** both closing notes said that a patch was applied, but not
  which version or how it was checked.
- The skill had no rule for repeated notes, and its rule for closing notes only covered
  vague ones. Both checks are now in `SKILL.md`.

**Report it produced (shortened)**

> # Remediation report: 2026-12-08
>
> **Summary:** `testuser1` tracks three vulnerabilities. Two are resolved, one is
> unfinished, and none are overdue. The most important action is to find out whether
> any system uses the compromised xz versions (CVE-2024-3094).
>
> ## Fix first
>
> | Rank | CVE | Priority | Status | Due | Why |
> |------|-----|----------|--------|-----|-----|
> | 1 | CVE-2024-3094 | 50, High | Open | 2026-12-23 | Highest possible CVSS score, but not listed as exploited and not due soon |
>
> ## Records to check
>
> - CVE-2014-0160: the same note was used for In Progress and Resolved.
> - CVE-2014-0160 and CVE-2021-44228: the closing notes name no version or proof.
> - Both were resolved 7 days after their due dates. Those dates had been moved to before
>   the CVEs were imported, so the lateness comes from the test.
>
> ## Finished (simulated)
>
> - CVE-2014-0160 and CVE-2021-44228, both Resolved on 2026-12-08.
>
> ## Recommended next actions
>
> 1. CVE-2024-3094: check whether any system uses xz 5.6.0 or later, and follow the
>    vendor's advisory.
> 2. CVE-2014-0160: note the installed OpenSSL version. The description names 1.0.1g as the
>    first fixed 1.0.1 version.
> 3. CVE-2021-44228: note the installed Log4j version. The description says that the
>    vulnerable feature was completely removed from 2.16.0.

## Use 3: final check with the MCP server

**Who ran it:** Adeola Ajayi, with `/vulnerability-remediation` in a new Claude Code session
on my Mac (Claude Code 2.1.340, manual permission mode, not auto mode), at commit `edf0641`.

**Data:** the same three real CVEs as in Use 2, in the database on my Mac. **All
remediation was simulated for testing.** No real system was checked or patched.

**What happened**

1. `vulntrack` connected with four tools.
2. The skill read the data only through the MCP server: `list_vulnerabilities` once and
   `get_vulnerability` three times. I approved each of these read-only tool calls.
3. No change was requested, and no approval form for a change appeared.
4. The report was shown in the terminal only.

**What the report found**

- Three tracked vulnerabilities: one unfinished, two resolved, none overdue.
- CVE-2024-3094: In Progress, Critical, CVSS 10.0, priority 50 (High), due 2026-12-23.
- CVE-2021-44228 and CVE-2014-0160: Resolved.
- Records to check: the notes name no software versions, CVE-2014-0160 has repeated
  notes, and earlier due-date changes have no recorded reason.
- It kept simulated remediation apart from real work on systems.

**How I checked it**

I compared the report with the dashboard and with each record and its history in the
browser. They matched. The histories have three entries for CVE-2024-3094, four for
CVE-2021-44228, and three for CVE-2014-0160, all from 2026-12-08. No new entries appeared
after the run, and the Git working tree stayed clean.

**What was learned**

- The finished skill works as intended with the MCP server: it reads every record and
  changes nothing when only a report is asked for.
- The checks added after Use 2 worked as intended in this test: the report identified the
  repeated remediation notes and the missing software version details.
- No change to `SKILL.md` or the application was needed.
