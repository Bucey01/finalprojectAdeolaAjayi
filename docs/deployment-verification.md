# PythonAnywhere Deployment Verification

Checks to confirm that PythonAnywhere can host the final project. They were run
before Phase 3, except the later-day database check, which was run after Phase 7.
They use a small throwaway test folder (`~/pa_check`) on PythonAnywhere. The final
application has **not** been deployed yet.

- **Account type:** Free
- **Performed by:** Adeola Ajayi, on PythonAnywhere
- **Results recorded:** 2026-12-07, and 2026-12-08 for the later-day database check

## Summary

| # | Check | Status |
|---|-------|--------|
| 1 | Outbound access to the NVD REST API | ✅ Passed |
| 2 | Persistent SQLite storage | ✅ Passed (across console sessions, a web app reload, and a later day) |
| 3 | Secure environment variable configuration | ✅ Passed |
| 4 | Flask hosting on a separate public URL | ✅ Passed |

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

- **Public URL:** <https://bucey02.pythonanywhere.com> (currently the throwaway
  test app, not the final project)
- **Web app expiry date:** January 7, 2027. Free web apps must be extended from
  the Web tab before this date to stay online.
