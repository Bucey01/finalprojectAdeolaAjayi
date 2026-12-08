# Agent Skill Usage Log

How the `vulnerability-remediation` Agent Skill
([SKILL.md](../.claude/skills/vulnerability-remediation/SKILL.md)) was used during
development. Each entry records the task, the steps used, the outcome, and what
changed because of it.

| # | Date | Task | Steps used | Outcome | Change it led to |
|---|------|------|------------|---------|------------------|
| 1 | 2026-12-08 | Check the new prioritization model and the skill itself on sample records | Review, prioritize, report | The ranking was sensible. The review rule for overdue work missed the most urgent record. | Corrected the rule in `SKILL.md` |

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
