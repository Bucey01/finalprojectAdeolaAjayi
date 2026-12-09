# PythonAnywhere Deployment Verification

**The final application is deployed** at <https://bucey02.pythonanywhere.com>. The
deployment and its tests are in [section 5](#5-final-application-deployed-phase-8). Since
December 9, 2026, it runs commit `de66341`, which has the CSRF fix from the final security
review. See [the redeployment](#redeployment-with-the-csrf-fix-phase-9).

Sections 1 to 4 are the earlier checks that PythonAnywhere can host the project. They
were run before Phase 3, except the later-day database check, which was run after
Phase 7. They used a small test app in its own folder (`~/pa_check`), and are kept here
as they were recorded.

- **Account type:** Free
- **Performed by:** Adeola Ajayi, on PythonAnywhere
- **Results recorded:** 2026-12-07, 2026-12-08 for the later-day database check, and
  2026-12-09 (UTC) for the final application

## Summary

| # | Check | Status |
|---|-------|--------|
| 1 | Outbound access to the NVD REST API | ✅ Passed |
| 2 | Persistent SQLite storage | ✅ Passed (across console sessions, a web app reload, and a later day) |
| 3 | Secure environment variable configuration | ✅ Passed |
| 4 | Flask hosting on a separate public URL | ✅ Passed |
| 5 | Final application deployed and tested in public | ✅ Passed |

## 1. Outbound access to the NVD REST API: passed

**Why it matters:** free PythonAnywhere accounts can only reach sites on an
allowlist, so access to NVD had to be tested.

**Request:** CVE API 2.0 at `https://services.nvd.nist.gov/rest/json/cves/2.0`,
looking up `CVE-2021-44228`.

| Item | Result |
|------|--------|
| HTTP status | 200 |
| Total results | 1 |
| CVE ID returned | CVE-2021-44228 |
| JSON data retrieved | Yes |
| NVD API key required | No |

**Conclusion:** the free account can retrieve real CVE data from NVD, so a paid
plan is not needed for NVD access. An API key remains optional; it raises
NVD's rate limit.

## 2. Persistent SQLite storage: passed

**Method:** `~/pa_check/db_check.py` adds one row to `~/pa_check/check.db` on
each run, then prints the row count and the first and last times (UTC). If
storage is persistent, the count keeps growing and the first time never changes.

| Step | Rows | First | Last | Status |
|------|------|-------|------|--------|
| Create the database | 1 | 2026-12-07T21:24:00.357390+00:00 | 2026-12-07T21:24:00.357390+00:00 | ✅ Passed |
| New console session | 2 | 2026-12-07T21:24:00.357390+00:00 | 2026-12-07T21:28:29.105371+00:00 | ✅ Passed |
| Written from the web app (Step 4d) | 4 | 2026-12-07T21:24:00.357390+00:00 | 2026-12-07T22:19:18.096338+00:00 | ✅ Passed |
| After a web app reload | 5 | 2026-12-07T21:24:00.357390+00:00 | 2026-12-07T22:25:04.858513+00:00 | ✅ Passed |
| On a later day, from the web app | 6 | 2026-12-07T21:24:00.357390+00:00 | 2026-12-08T22:30:34.993473+00:00 | ✅ Passed |

**Results on 2026-12-07:** in the new console session `check.db` was still there (8192
bytes) and the first time was unchanged, so the original row was kept across
console sessions. After a web app reload the first time was still unchanged and
the row count went from 4 to 5 (screenshot captured).

**Later-day check on 2026-12-08:** at about 5:30 PM EST (22:30 UTC), I opened
<https://bucey02.pythonanywhere.com/db> in Chrome. The full output was:

```json
{"first":"2026-12-07T21:24:00.357390+00:00","last":"2026-12-08T22:30:34.993473+00:00","rows":6}
```

| Compared with the last check on 2026-12-07 | Before | Now |
|--------------------------------------------|--------|-----|
| First time | 2026-12-07T21:24:00.357390+00:00 | The same |
| Rows | 5 | 6, one more for this visit |
| Last time | 2026-12-07T22:25:04.858513+00:00 | 2026-12-08T22:30:34.993473+00:00, about 24 hours later |

A screenshot was captured as evidence. It is not stored in this repository.

**Conclusion:** the original row was kept and the count continued from 5, so the database
file was not reset between the two days. SQLite storage on this account is persistent
enough for the final project. This does not replace backups.

## 3. Secure environment variable configuration: passed

To confirm: a secret stored in a private `.env` file (permissions `600`) is
loaded by the app without its value being displayed or committed to Git.

| Step | Result | Status |
|------|--------|--------|
| 3a. Create a virtual environment and install `python-dotenv` | Python 3.13.1, python-dotenv 1.2.4 | ✅ Passed |
| 3b. Create a private `.env` file | Permissions `-rw-------` (600), 100 bytes | ✅ Passed |
| 3c. Load the secret from `.env` | Not set before loading, set after; key length 64; `FLASK_CONFIG` is `production`; permissions `0o600` | ✅ Passed |
| Load the secret inside a web app (Step 4d) | `/env` on the public URL: key set, length 64, value never shown | ✅ Passed |

**Note on 3a:** `pip show python-dotenv | head -2` also printed a
`BrokenPipeError`. It is harmless: `head` closed the pipe after two lines while
`pip` was still writing. The installation was not affected.

## 4. Flask hosting on a separate public URL: passed

To confirm: a minimal Flask test app runs over HTTPS at the account's
`pythonanywhere.com` address.

| Step | Result | Status |
|------|--------|--------|
| 4a. Install Flask in the test virtual environment | Python 3.13.1, Flask 3.1.3, Werkzeug 3.1.9 | ✅ Passed |
| 4b.1. Create `flask_app.py` with imports and Flask setup | 10 lines | ✅ Passed |
| 4b.2. Append the home and environment routes | 19 lines | ✅ Passed |
| 4b.3. Append the database route and verify the file | 28 lines, syntax check OK | ✅ Passed |
| 4b, Part 2. Test the app in a console | `/`: 200, status ok. `/env`: 200, key set, length 64. `/db`: 200, 3 rows, first 2026-12-07T21:24:00.357390+00:00 (unchanged), last 2026-12-07T22:03:35.730280+00:00 | ✅ Passed |
| 4c.1. Create the web app and set its virtual environment | `bucey02.pythonanywhere.com`, Python 3.13, virtualenv `/home/Bucey02/pa_check/venv`, no warnings | ✅ Passed |
| 4c.2. Set the WSGI file and reload | WSGI file saved, Force HTTPS on, reloaded without errors | ✅ Passed |
| 4d. Open the public URL over HTTPS | `/`: status ok. `/env`: key set, length 64. `/db`: 4 rows, first 2026-12-07T21:24:00.357390+00:00 (unchanged), last 2026-12-07T22:19:18.096338+00:00. HTTPS working; four screenshots captured | ✅ Passed |

- **Public URL:** <https://bucey02.pythonanywhere.com> (the test app at the time of these
  checks, and the final application since Phase 8)
- **Web app expiry date:** January 7, 2027. Free web apps must be extended from
  the Web tab before this date to stay online.

## 5. Final application deployed (Phase 8)

- **Performed by:** Adeola Ajayi, on PythonAnywhere, and in Chrome and the Terminal on a Mac
- **AI assistance:** Claude Code wrote the commands and test steps, and this record from the
  reported results. It had no access to the PythonAnywhere account.
- **Dates:** 2026-12-08 to 2026-12-09 (UTC)
- **Version deployed:** commit `400ca23`
- **Automated tests of this version:** 234 passed on the Dev Box and on the Mac. They were
  not run on PythonAnywhere.
- **Data:** the accounts `demo1` and `demo2`. The CVEs are real, but **the remediation was
  simulated**. No real system was checked or patched.

Screenshots were captured as evidence. They are not stored in this repository.

### Backup of the test app

| Check | Result | Status |
|-------|--------|--------|
| Storage before the backup | 20.0 MB of 512 MB used | ✅ Passed |
| Files and WSGI file copied to `~/pa_check_backup` | Identical to the originals | ✅ Passed |
| Database copy | Same SHA-256 checksum, integrity ok, 6 rows | ✅ Passed |
| Private backup | Folder permissions 700, `.env` 600 | ✅ Passed |
| Test app after the switch | Files unchanged, and its virtual environment is still there | ✅ Passed |

### Installation and settings

| Check | Result | Status |
|-------|--------|--------|
| Code cloned from GitHub | Commit `400ca23`, no local changes | ✅ Passed |
| Separate virtual environment | Python 3.13.1, packages from `requirements.txt`, no broken requirements, 100 MB used in total | ✅ Passed |
| New `.env` | Permissions 600, ignored by Git. The key has 64 characters, differs from the test app's key, and was never shown | ✅ Passed |
| Production mode | Debug is off | ✅ Passed |
| Separate, empty database | Integrity ok, folder permissions 700, file 600 | ✅ Passed |
| Pages and NVD, tested in a console before going public | Expected status codes, and CVE-2021-44228 retrieved | ✅ Passed |

### Public tests

| # | Check | Result | Status |
|---|-------|--------|--------|
| 1 | HTTPS | HTTP redirects to HTTPS. All five security headers are sent, and the cookie is `Secure`, `HttpOnly`, and `SameSite=Lax` | ✅ Passed |
| 2 | Accounts | A short password was refused. Registration, login, and logout work, and the dashboard needs a login | ✅ Passed |
| 3 | NVD search | `CVE-123` was refused, `openssl` gave 20 results, and CVE-2024-3094 was found | ✅ Passed |
| 4 | Import and priority | CVE-2024-3094: priority 50, due 2026-12-24. CVE-2021-44228: priority 80, due 2026-12-23, ranked first. For a tracked CVE, the search showed "Already tracked" instead of the button | ✅ Passed |
| 5 | Workflow | From Open, only In Progress and Accepted Risk were offered. Later, Resolved without a note was refused, and not recorded in the history | ✅ Passed |
| 6 | Data after a web app reload | Login, status, due date, and both history entries were kept | ✅ Passed |
| 7 | Separate users | `demo1` and `demo2` got the 404 page for each other's records, the same page as for a record that does not exist | ✅ Passed |
| 8 | Login limit | After five wrong passwords for `demo2`, even the right one was refused. `demo1` could log in meanwhile, and `demo2` could after the waiting time | ✅ Passed |
| 9 | Error page | An unknown address showed the app's 404 page without internal details. The test app's `/db` page is gone (404) | ✅ Passed |
| 10 | Error log after all tests | 0 lines | ✅ Passed |

**Observation:** Claude Code also sent about a dozen quick requests to the site from the Dev
Box. The first ones gave the expected results. After that, the Dev Box could not connect to
any PythonAnywhere address that was tried, while the site still worked on the Mac. The cause
is not known.

### Going back to the test app

1. Copy the old WSGI file back:
   `cp ~/pa_check_backup/wsgi_backup.py /var/www/bucey02_pythonanywhere_com_wsgi.py`
2. In the Web tab, set the virtual environment to `/home/Bucey02/pa_check/venv`, and the
   source code folder back to its earlier value.
3. Reload the web app.

This was prepared but not carried out, because the deployment worked.

### Redeployment with the CSRF fix (Phase 9)

- **Performed by:** Adeola Ajayi, on PythonAnywhere, and in Chrome and the Terminal on a Mac
- **Date:** 2026-12-09
- **Version deployed:** commit `de66341`, which refuses a CSRF token with non-ASCII
  characters with 400 instead of a server error
- **Automated tests of this version:** 235 passed on the Dev Box and on the Mac

| Step | Result | Status |
|------|--------|--------|
| Back up the production database to `~/vulntrack_backups/before_de66341.db` | Created privately, integrity ok | ✅ Passed |
| `git pull` | Now at `de66341`, no local changes. `.env` and the database were not touched | ✅ Passed |
| Install packages and reload | No broken requirements, reloaded, `/health` ok | ✅ Passed |
| CSRF fix in public | A non-ASCII token and a wrong token were both refused with 400 | ✅ Passed |
| Accounts and records kept | `demo1` and `demo2`, their records, due dates, and history were unchanged | ✅ Passed |
| A valid change | A simulated note was saved on `demo1`'s CVE-2024-3094, and its status and due date stayed the same | ✅ Passed |
| Error log | One entry, `OSError: write error` at 19:21:21, logged before the public tests. No new errors | ✅ Passed |

The `OSError: write error` entry usually means that a browser closed the connection before
a response was finished. It is likely unrelated to the security fix.

Screenshots were captured as evidence. They are not stored in this repository.
