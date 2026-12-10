# Cybersecurity Vulnerability Tracking Dashboard

A Flask web application for tracking and remediating software vulnerabilities
(CVEs). It pulls vulnerability data from the **National Vulnerability Database
(NVD) API**, stores it in a local **SQLite** database, ranks vulnerabilities
by risk, and tracks each one through a remediation workflow with deadlines,
notes, and progress status.

> **Live site:** <https://bucey02.pythonanywhere.com>
>
> **Current status:** All phases, 1 to 9, are complete.
> Users can register, log in,
> search live NVD data, import CVEs into their own list, take each one through a
> remediation workflow, and see on the dashboard what to fix first. An Agent Skill
> reviews the records and drafts a report, and an MCP server lets an AI assistant
> read and update them.

---

## Project Purpose

Security teams and system administrators have to keep up with a steady stream
of newly published vulnerabilities. Knowing that a CVE exists is not enough:
teams need to decide what to fix first, assign deadlines, and confirm that the
fix actually happened. This project gives them one place to:

- pull current CVE data from an authoritative public source (NIST NVD),
- rank vulnerabilities by risk, not just by raw CVSS score,
- track each vulnerability from discovery to remediation, with deadlines,
  overdue alerts, and a history of remediation notes.

### Why the NVD API and Flask

- **NVD API:** I chose the NVD API because it provides standardized and publicly
  available vulnerability information, including CVE identifiers, descriptions, severity
  ratings, and CVSS scores. This aligns with my professional experience in system
  administration, vulnerability management, patch management, and remediation.
- **Flask:** I chose Flask because it is a lightweight and flexible Python web framework
  that allows me to implement authentication, database integration, vulnerability
  tracking, and customized remediation workflows without unnecessary complexity.

## Instructor Feedback

The instructor **approved the project outline**, with this feedback:

> Several classmates are also building NVD vulnerability dashboards. To set
> this project apart, consider adding a **remediation-status workflow**, a
> **prioritization model**, or a **defined asset inventory**.

The instructor also asked for clearly defined, reusable Agent Skill steps (review
records, prioritize remediation, and draft a report), and for my Hermes Lab experience
to confirm the choice of an MCP server and an Agent Skill.

### How this project responds

This project differentiates itself by focusing on **what happens after a
vulnerability is found**: prioritizing it and tracking its remediation. It
adopts the remediation-status workflow and the prioritization model. A defined asset
inventory was not built.

| # | Differentiator | Instructor recommendation it addresses |
|---|----------------|----------------------------------------|
| 1 | Vulnerability remediation status tracking | Remediation-status workflow |
| 2 | Risk-based vulnerability prioritization | Prioritization model |
| 3 | Remediation deadlines and overdue vulnerability identification | Remediation-status workflow |
| 4 | Remediation notes and progress tracking | Remediation-status workflow |
| 5 | Dashboard summarizing vulnerability severity and remediation status | Remediation-status workflow and prioritization model |

A standard NVD dashboard only *displays* CVE data. This application turns
that data into a **managed remediation workflow**.

### Final project requirements (Week 13, 15, and 16 instructions)

The Week 13, 15, and 16 final project instructions and the instructor's feedback set
these requirements:

| Requirement | Where it is met |
|-------------|-----------------|
| Differentiate through a **remediation-status workflow** | Phase 4: `app/workflow.py`, with statuses, deadlines, overdue checks, notes, and history |
| Differentiate through a **prioritization model** | Phase 5: `app/priority.py`, with scores and visible reasons on the list and dashboard |
| An **Agent Skill** with reusable steps: **review vulnerability records**, **prioritize remediation**, and **draft a report** | `.claude/skills/vulnerability-remediation/SKILL.md`, with one section for each step. First version in Phase 5, connected to the MCP server in Phase 7 |
| The Agent Skill is **used during development** and that use is **documented** | `docs/agent-skill-usage.md` |
| An **MCP server** driven by Claude Code (graduate requirement) | Phase 6: `mcp_server.py`, with four tools and approval of every change. Tests in `docs/mcp-verification.md` |
| Use the **Hermes Lab** to confirm the MCP server and Agent Skill decision | [Why Both an MCP Server and an Agent Skill](#why-both-an-mcp-server-and-an-agent-skill) |
| Graduate students **deploy the application on a public server** (no specific host required) | Phase 8: <https://bucey02.pythonanywhere.com>, with tests in `docs/deployment-verification.md` |
| Submit the GitHub link, the deployment link, and a narrated recording together | Phase 9 |

### Deployment decision

- **Preferred host: PythonAnywhere.** This choice is only confirmed once two
  checks pass on the PythonAnywhere account:
  1. **NVD API connectivity:** the app can reach
     `https://services.nvd.nist.gov` from PythonAnywhere. Some hosting plans
     restrict outbound internet access, so this must be tested, not assumed.
  2. **Persistent SQLite storage:** the database file survives app reloads
     and restarts.

  These checks were planned before the NVD client was built (before Phase 3),
  so that a different host could be chosen early if either check failed.

  *Update, December 7, 2026:* the NVD check passed. The SQLite file survived a
  new console session and a web app reload; a later-day check is still
  pending. Local development continues meanwhile, because a failure would
  change the host, not the features.

  *Update, December 8, 2026:* the later-day check passed, so PythonAnywhere is
  confirmed as the host. See [the deployment checks](docs/deployment-verification.md).
  The final application had **not** been deployed yet at that point.

  *Update, December 9, 2026 (UTC):* the final application is deployed. See
  [Phase 8](#phase-8-what-was-built).
- **Separate from Mini Project 6.** The existing FHSU Mini Project 6 website
  stays unchanged. The final project is developed and deployed separately.

## Feature Status

| Feature | Status |
|---------|--------|
| Project structure, virtual environment, dependencies | ✅ Completed (Phase 0) |
| `.gitignore` protection for secrets, databases, and the venv | ✅ Completed (Phase 0) |
| `.env.example` configuration template | ✅ Completed (Phase 0) |
| Flask application factory | ✅ Completed (Phase 1) |
| Development / testing / production configuration, secret-key checks | ✅ Completed (Phase 1) |
| Homepage, base template with navigation, responsive CSS | ✅ Completed (Phase 1) |
| Dashboard layout with placeholder statistics | ✅ Completed (Phase 1) |
| Custom 404 and 500 error pages | ✅ Completed (Phase 1) |
| `/health` health-check endpoint | ✅ Completed (Phase 1) |
| Basic security headers | ✅ Completed (Phase 1) |
| SQLite database setup (`users` table, `flask init-db`) | ✅ Completed (Phase 2) |
| User registration, login, and logout | ✅ Completed (Phase 2) |
| Salted password hashing (Werkzeug, scrypt) | ✅ Completed (Phase 2) |
| Server-side form validation and CSRF protection | ✅ Completed (Phase 2) |
| Session management and login-protected dashboard | ✅ Completed (Phase 2) |
| NVD API client: look up by CVE ID, search by keyword | ✅ Completed (Phase 3.1) |
| `vulnerabilities` table with a separate list for each user | ✅ Completed (Phase 3.2) |
| NVD search, import, and tracked-list pages | ✅ Completed (Phase 3.2) |
| Remediation status workflow with enforced rules | ✅ Completed (Phase 4) |
| Remediation deadlines and overdue identification | ✅ Completed (Phase 4) |
| Remediation notes and history | ✅ Completed (Phase 4) |
| Search and filter within the tracked list | ✅ Completed (Phase 4) |
| Risk-based prioritization with visible reasons | ✅ Completed (Phase 5) |
| Severity and remediation-status dashboard | ✅ Completed (Phase 5) |
| Agent Skill, first version: review records, prioritize remediation, draft a report (graduate requirement) | ✅ Completed (Phase 5) |
| Agent Skill usage log (`docs/agent-skill-usage.md`) | ✅ Completed (Phases 5 to 9), three recorded uses |
| MCP server with four tools (graduate requirement) | ✅ Completed (Phase 6) |
| Agent Skill connected to the MCP server, with user approval for changes | ✅ Completed (Phase 7) |
| pytest test suite (235 tests) | ✅ Completed |
| Login limit and HTTPS-only header for public use | ✅ Completed (Phase 8) |
| Public deployment on PythonAnywhere | ✅ Completed (Phase 8) |

## Phase 1: What Was Built

### Application factory

`create_app()` in `app/__init__.py` builds the app. It picks a configuration,
checks it, registers the routes and error pages, and adds security headers.
Using a factory means the tests can create a fresh app with the testing
configuration, without any global app object.

### Configuration (`app/config.py`)

Settings come from environment variables, which `python-dotenv` loads from the
git-ignored `.env` file. `FLASK_CONFIG` picks the environment:

| Environment | Used for | Key settings |
|-------------|----------|--------------|
| `development` (default) | Local work | Debug on. If `SECRET_KEY` is missing, a random key is generated for that run only. |
| `testing` | pytest | `TESTING` on, fixed test-only key |
| `production` | Real deployment | Debug off, session cookie sent only over HTTPS. **Refuses to start** if `SECRET_KEY` is missing, a known placeholder (such as `change-me`), or shorter than 32 characters. |

All environments set the session cookie to `HttpOnly` and `SameSite=Lax`.

### Routes

| URL | Page | File |
|-----|------|------|
| `/` | Homepage describing the project's features | `app/templates/index.html` |
| `/dashboard` | Dashboard layout. Severity counts, status counts, overdue list, and top-priority list were placeholders in Phase 1 and show real data since Phase 5. | `app/templates/dashboard.html` |
| `/health` | JSON health check: `{"service": "vulnerability-dashboard", "status": "ok"}` | `app/routes.py` |
| any unknown URL | Custom 404 page | `app/templates/errors/404.html` |
| server error | Custom 500 page that never shows error details | `app/templates/errors/500.html` |

Every page extends `app/templates/base.html`, which holds the navigation bar
and footer. `app/static/css/style.css` is mobile-first: one column on phones,
two on tablets, four on wide screens.

### Security headers

Every response carries these headers, and the last one only in production:

- `X-Content-Type-Options: nosniff`: stops the browser from guessing file types
- `X-Frame-Options: DENY`: stops other sites from framing the app (clickjacking)
- `Referrer-Policy: strict-origin-when-cross-origin`: limits what URLs leak to other sites
- `Content-Security-Policy: default-src 'self'`: the browser only loads scripts, styles, and images from this app, which blocks most injected content. For this reason the templates use no inline styles or scripts.
- `Strict-Transport-Security: max-age=31536000`: after the first HTTPS visit, the browser uses only HTTPS for this site for one year (added in Phase 8)

## Phase 2: What Was Built

### SQLite database (`app/db.py`, `app/schema.sql`)

- Uses Python's built-in `sqlite3` module. One connection is opened per
  request and closed when the request ends.
- The database file is `instance/vuln_tracker.db` by default (change it with
  `DATABASE_PATH` in `.env`). The `instance/` folder and all `*.db` files are
  git-ignored, so the database is never committed.
- The tables are created automatically when the app starts. You can also run
  `flask --app run.py init-db`. Both are safe to repeat: `CREATE TABLE IF NOT
  EXISTS` keeps existing data.
- Phase 2 has one table, `users`: `id`, `username` (unique, case-insensitive),
  `password_hash`, and `created_at`. Phase 3 adds the `vulnerabilities` table.
- Every query uses `?` placeholders, never string formatting, so user input
  cannot change the SQL (prevents SQL injection).

### Authentication (`app/auth.py`)

| URL | Method | Purpose |
|-----|--------|---------|
| `/auth/register` | GET, POST | Create an account |
| `/auth/login` | GET, POST | Log in |
| `/auth/logout` | POST only | Log out (a button in the navigation bar) |

- **Password hashing:** passwords are stored as salted hashes made by
  Werkzeug's `generate_password_hash` (scrypt), never as plain text. Each hash
  has its own random salt, so two users with the same password get different
  hashes.
- **Validation (server-side):** username 3 to 30 characters (letters, numbers,
  `.`, `-`, `_`); password 12 to 128 characters; both password fields must
  match; usernames must be unique, ignoring case. The browser's own checks
  are switched off (`novalidate`) so the server's checks are always the ones
  that apply.
- **Login errors:** the same message, "Invalid username or password.", for a
  wrong username or a wrong password, so the form does not reveal which
  usernames exist.
- **Login limit (added in Phase 8):** after 5 failed logins for one username within
  15 minutes, further attempts get **429 Too Many Requests**, even with the right
  password, until the oldest failure is 15 minutes old. Unknown usernames are treated
  the same way. The limit is per username, so it does not stop someone who tries one
  password on many usernames, and someone could use it to block a user for a while.
- **Sessions:** on login the old session is cleared and a new one started
  (prevents session fixation). Sessions expire after 2 hours. The session
  cookie is `HttpOnly` and `SameSite=Lax`, and `Secure` (HTTPS only) in
  production. Flask signs the cookie with `SECRET_KEY`, so it cannot be
  altered.
- **Protected routes:** the `@login_required` decorator sends visitors who are
  not logged in to the login page. `/dashboard` uses it. After logging in,
  the user returns to the page they asked for, but only if that is a page on
  this site (prevents open redirects).
- **Logout** only accepts POST with a CSRF token, so another website cannot
  log a user out with a link.

### CSRF protection (`app/csrf.py`)

Cross-site request forgery (CSRF) is when another website makes a logged-in
user's browser submit a form to this app. To prevent it:

1. Each session gets a random secret token (`secrets.token_urlsafe`).
2. Every form includes the token in a hidden field.
3. Before every POST request, the app compares the submitted token with the
   session's token using `hmac.compare_digest`. A missing or wrong token is
   rejected with **400 Bad Request**.

Another website cannot read the token, so it cannot build a valid request.
This is about 30 lines of code with no extra package, so every step can be
explained.

## Phase 3: What Was Built

### NVD client (`app/nvd.py`)

The client only talks to NVD. It does not know about pages or the database, so
it can be tested alone and reused later.

| Function | Result |
|----------|--------|
| `fetch_cve("CVE-2021-44228")` | One CVE, or `None` if NVD has no such CVE |
| `search_cves("openssl")` | Up to 20 matching CVEs, newest first |

Each CVE is a simple dictionary: `cve_id`, `description`, `severity`,
`cvss_score`, `cvss_version`, `published`, and `known_exploited`.

Design decisions, based on what the real API returned:

- **Newest first:** NVD lists the oldest matches first, so when there is more
  than one page the client makes a second request for the last page.
- **Which CVSS score:** a CVE can have several. The client prefers version 3.1,
  then 3.0, 4.0, and 2.0, and the "Primary" assessment within a version.
- **No score yet:** new CVEs often have none. They are `UNKNOWN`, never 0,
  because 0 would suggest that the vulnerability is harmless.
- **Known exploited:** true when NVD shows that CISA lists the CVE as exploited
  in real attacks. The prioritization model (Phase 5) uses it.
- **Input is checked first:** an invalid CVE ID or keyword never reaches NVD.
- **Clear errors:** timeouts, connection failures, the request limit, a rejected
  API key, and unreadable replies all become an `NVDError` with a message that
  is safe to show users.
- **API key:** optional, read from `NVD_API_KEY` in `.env`, and sent as a header
  so that it never appears in a URL.

### Tracked vulnerabilities (`app/vulnerabilities.py`, `app/vulnerability_routes.py`)

| URL | Method | Purpose |
|-----|--------|---------|
| `/vulnerabilities/` | GET | The user's tracked vulnerabilities |
| `/vulnerabilities/search?q=...` | GET | Search NVD by CVE ID or keyword; saves nothing |
| `/vulnerabilities/import` | POST only | Add one CVE to the user's list |

All three require login. The code has two layers: `vulnerabilities.py` holds
the database functions, and `vulnerability_routes.py` handles the web pages.
The database functions contain no web code, so that the MCP server can reuse
them.

Design decisions:

- **Each user has a separate list.** The app was planned to be public with open
  registration, so a shared list would let any visitor change the data. Every
  query filters by `user_id`, which comes from the session, never from a form.
- **The server fetches the details again on import.** The form sends only the
  CVE ID. If it also sent the score, a user could edit it and save false data.
- **No duplicates:** `UNIQUE (user_id, cve_id)` in the database means that a user
  tracks each CVE once, while different users can track the same CVE.
- **Imports are a snapshot.** A CVE's score is stored as it was when imported and
  is not refreshed automatically.
- **Escaped output:** Jinja escapes all text from users and from NVD, so a
  description containing HTML is shown as text (prevents cross-site scripting).

## Phase 4: What Was Built

This is the main difference from a standard NVD dashboard: it manages what
happens **after** a vulnerability is found.

### Status workflow (`app/workflow.py`)

| Status | Meaning | Can move to |
|--------|---------|-------------|
| Open | Not started (every import starts here) | In Progress, Accepted Risk |
| In Progress | Someone is working on it | Mitigated, Resolved, Accepted Risk, Open |
| Mitigated | A workaround reduces the risk; the permanent fix is still due | Resolved, In Progress |
| Resolved | Fixed | In Progress (reopened) |
| Accepted Risk | A decision not to fix it | In Progress |

- **Rules are enforced on the server.** An Open vulnerability cannot jump straight
  to Resolved, even if someone alters the form.
- **A note is required** for Mitigated, Resolved, and Accepted Risk, so every
  such claim has a recorded explanation.
- **The rules are in one file** with no web or database code, so that the MCP
  server follows the same rules as the website.

### Deadlines and overdue

Each import gets a default due date, which the user can change:

| Vulnerability | Days to fix |
|---------------|-------------|
| Known exploited, any severity | 14 |
| Critical | 15 |
| High, or no severity yet | 30 |
| Medium | 90 |
| Low or None | 180 |

These are this project's own defaults. A vulnerability is **overdue** when its due
date has passed and it is not Resolved or Accepted Risk. Overdue is calculated
each time a page is shown, not stored, so it is never out of date. Dates use UTC.

### Notes and history

Every status change, due date change, and note adds a time-stamped row to the
`remediation_history` table. The app never edits or deletes these rows. A change
and its history row are saved in one transaction: both are saved, or neither is.

### Pages

| URL | Method | Purpose |
|-----|--------|---------|
| `/vulnerabilities/` | GET | List, filtered by text, status, severity, or overdue; highest priority first |
| `/vulnerabilities/<id>` | GET | One vulnerability with its forms and history |
| `/vulnerabilities/<id>/status` | POST only | Change the status |
| `/vulnerabilities/<id>/due-date` | POST only | Change the deadline |
| `/vulnerabilities/<id>/notes` | POST only | Add a progress note |

Another user's vulnerability gives the same 404 page as one that does not exist.

### Upgrading an existing database

Databases created in Phase 3 are upgraded when the app starts. `upgrade_db()` in
`app/db.py` adds the new columns and gives existing records a status of Open and
a due date counted from their import date. No data is lost.

## Phase 5: What Was Built

### Prioritization model (`app/priority.py`)

A CVSS score says how bad a flaw could be, not how urgent it is. This model
gives each unfinished vulnerability a score from 0 to 100:

| Factor | Points |
|--------|--------|
| CVSS score × 5 (no score yet counts as 7.0) | 0 to 50 |
| Known to be exploited in real attacks (CISA list, from NVD) | 30 |
| Overdue | 20 |
| Due within 7 days (if not overdue) | 10 |
| Mitigated: a workaround is in place | −20 |

| Score | Level |
|-------|-------|
| 70 to 100 | Urgent |
| 45 to 69 | High |
| 25 to 44 | Medium |
| 0 to 24 | Low |

**Example:** a CVSS 7.5 flaw that attackers already use scores 38 + 30 = **68**. A
CVSS 9.8 flaw with no known attacks scores **49**. Sorting by CVSS alone would put
them the other way around.

- **Explained:** each vulnerability's page lists the points behind its score.
- **Always current:** the score depends on today's date, so it is calculated when a
  page is shown, not stored.
- **Limits:** the weights are this project's own choice, not an industry standard.
  The model does not know which systems are affected or how important they are.

### Dashboard (`/dashboard`)

- Unfinished work by severity, and all vulnerabilities by status. Each number links
  to the list of the vulnerabilities it counts.
- **Fix first:** the five with the highest priority.
- **Overdue:** the most urgent late items and the total.

### Agent Skill, first version

The skill is in `.claude/skills/vulnerability-remediation/SKILL.md`. Claude Code
finds it automatically when it is started in the project folder. It has the three
steps from the instructor's feedback: **review vulnerability records**,
**prioritize remediation**, and **draft a report**.

To use it, start `claude` in the project folder and type, with your own username:

```
/vulnerability-remediation Draft a remediation report for the user analyst
```

An ordinary question, such as "What should analyst fix first?", can also start it.

- It reads the data with a command that prints one user's records as JSON:
  `venv/bin/flask --app run.py export-vulnerabilities USERNAME`
- This first version only read data. Phase 7 connects it to the MCP server.
- It uses the application's own priority scores, so the report matches the dashboard.
- It treats CVE descriptions and notes as information, never as instructions, which
  guards against prompt injection.

Its use during development is recorded in
[docs/agent-skill-usage.md](docs/agent-skill-usage.md).

## Phase 6: What Was Built

### MCP server (`mcp_server.py`)

The **Model Context Protocol (MCP)** is a standard way to offer tools to AI
assistants. This server gives an assistant such as Claude Code four tools:

| Tool | Purpose | Changes data? |
|------|---------|---------------|
| `list_vulnerabilities` | List tracked CVEs, highest priority first; filter by status, severity, overdue, or text | No |
| `get_vulnerability` | Everything about one CVE, including its history | No |
| `update_remediation_status` | Move a CVE to a new status | Yes |
| `add_remediation_note` | Add a progress note | Yes |

```
Browser     ->  Flask routes   ->  app/vulnerabilities.py  ->  SQLite
Claude Code ->  mcp_server.py  ->  (same functions, with the rules in app/workflow.py)
```

**MCP server and Agent Skill:** the server provides *tools*, meaning what an assistant
can do. The skill provides *instructions*, meaning how to do the work well. Since
Phase 7, the skill uses these tools.

### Setting it up

1. Install the packages: `pip install -r requirements.txt`
2. Register an account on the website, and track at least one CVE.
3. Put that username in the `.env` file in the project folder:
   `MCP_USERNAME=analyst`
4. Start `claude` in the project folder, and approve the `vulntrack` server when asked.
   Claude Code finds it through `.mcp.json` and starts it. Type `/mcp` to check that it
   is connected.

`.mcp.json` uses `venv/bin/python`, so the virtual environment must be named `venv`. On
Windows, change it to `venv\\Scripts\\python.exe`.

Example requests:

- "Which of my vulnerabilities are unfinished, and what should I fix first?"
- "Move CVE-2024-3094 to In Progress with the note: checking installed xz versions."
- "Mark CVE-2024-3094 as Open, then Resolved." (The workflow refuses the second step.)

### Security

- **One user:** `MCP_USERNAME` decides whose records are used. No tool accepts a username,
  so an assistant cannot reach another user's data.
- **Local only:** Claude Code starts the server as a process on the same computer and talks
  to it through standard input and output. It opens no network port. It asks for no
  password, because anyone who can start it can already read the database file.
- **Same rules:** the tools call the same functions as the website, so an assistant cannot
  skip workflow steps or required notes.
- **Traceable:** changes are marked "by AI assistant" in the remediation history.
- **Limited:** there are no tools to delete anything, change a deadline, or import a CVE.
- **Human approval:** the server shows you the exact change in a form and saves it only if
  you choose yes and accept. This is enforced in code, so it also works in Claude Code's
  auto mode. It was added in Phase 7, after a
  [failed test](docs/mcp-verification.md#failed-test-a-note-was-saved-without-approval-2026-12-08).
  It does not cover an assistant that opens the database file directly with a shell command.
- **Prompt injection:** the server tells the assistant to treat CVE descriptions and notes as
  data, never as instructions. This lowers the risk but cannot remove it, which is why
  the limits above matter.
- **No leaked details:** an unexpected error reaches the assistant without internal
  information.

The results of the manual tests in Claude Code are in
[docs/mcp-verification.md](docs/mcp-verification.md).

## Phase 7: What Was Built

### Agent Skill connected to the MCP server

The skill now gets its data from the `vulntrack` MCP server:

| Step in the skill | MCP tools it uses |
|-------------------|-------------------|
| Review vulnerability records | `list_vulnerabilities`, `get_vulnerability` |
| Prioritize remediation | The priority scores and reasons from the same results |
| Draft a report | None: it is written in the conversation |
| Record a decision, only if the user asks | `update_remediation_status`, `add_remediation_note` |

What changed, and why:

- **Right person:** the server now says whose records it returns, and the skill stops if
  that is not the user who was asked for. It must not suggest another way to reach that
  user's records.
- **Other sources:** if the server is not connected, the skill uses the export command, and
  then pasted JSON. This comes from the second entry in the usage log.
- **Permission for changes:** asking for a report is not permission to change records. My
  test showed that Claude could save a note without asking, so the MCP server now asks for
  approval itself. The skill tells Claude to stop if the answer is no.
- **Honest notes:** it writes only what the user said, and marks simulated work as simulated.

To use both together, set up the MCP server as described under Phase 6, start `claude` in
the project folder, and type, with your own username:

```
/vulnerability-remediation Draft a remediation report for the user analyst
```

## Phase 8: What Was Built

### Public deployment

The application runs at <https://bucey02.pythonanywhere.com> on a free PythonAnywhere
account. All [deployment checks and public tests](docs/deployment-verification.md#5-final-application-deployed-phase-8)
passed. The CVEs in those tests are real, but the remediation was simulated: no real system
was checked or patched.

| Part | How it is set up |
|------|------------------|
| Code | Cloned from this repository, with its own virtual environment |
| Start | PythonAnywhere's WSGI file loads `.env` from its exact location and calls `create_app("production")`. It contains no secrets |
| Secrets | A new `SECRET_KEY` in a private `.env` file (permissions 600), which is not in Git |
| Database | A separate SQLite file in `instance/` (folder 700, file 600) |
| HTTPS | PythonAnywhere redirects HTTP to HTTPS, and the app tells browsers to keep using it |

The WSGI file, with `USERNAME` in place of the account name:

```python
import sys

from dotenv import load_dotenv

PROJECT = "/home/USERNAME/finalprojectAdeolaAjayi"
load_dotenv(PROJECT + "/.env")
sys.path.insert(0, PROJECT)

from app import create_app

application = create_app("production")
```

The exact location matters, because `.env` may not be found when the app starts from another
folder. The file asks for production mode itself, so without a real key the app stops
instead of starting in debug mode.

### Protection for public use

A [login limit](#authentication-appauthpy) and the `Strict-Transport-Security`
[header](#security-headers) were added before the site went public. Claude Code wrote them,
and I reviewed and approved them.

### Limits

- **MCP server:** it does not run on PythonAnywhere. Claude Code starts it on the computer
  where the project is used, and it works with the database on that computer. I use it on my
  Mac. It was developed on the university Dev Box and tested there with sample data. Its
  changes do not appear on the public site.
- **Open registration:** anyone can create an account, so that the site can be reviewed.
  Each user sees only their own list. There is no limit on new accounts.
- **Backups:** the public database is not backed up automatically.
- **Free account:** the web app expires on January 7, 2027, unless it is extended in the
  Web tab.

### Updating the site

In a PythonAnywhere console, then **Reload** in the Web tab:

```bash
cd ~/finalprojectAdeolaAjayi
git pull
venv/bin/pip install --no-cache-dir -r requirements.txt
```

## Why Both an MCP Server and an Agent Skill

Both are graduate requirements, and I had already planned to use both. My experience in the
Hermes Lab, an earlier course assignment, confirmed that decision.

### What I did in the Hermes Lab

I configured the Hermes AI agent in a Linux container on the course server and connected it
to a Telegram bot. I completed three automation tasks: a Linux system health check, a
package inventory and verification, and an application log analysis.

I also created a reusable Agent Skill, `linux-health-check`. It told Hermes how to collect
system information, check memory and disk use, identify filesystems at or above 80 percent,
and write a structured Markdown report. I confirmed in the execution transcript that Hermes
used the skill, and compared the SHA-256 checksums of the original and the repository copy.

### What I found, and how it applies here

| What I observed in the lab | How this project addresses it |
|----------------------------|-------------------------------|
| Hermes could use its tools to collect information, do repetitive tasks, and write structured reports | The **MCP server** gives the assistant four defined tools for vulnerability records |
| A reusable skill standardized repetitive tasks, and I did not have to repeat the same instructions | The **Agent Skill** holds the steps for reviewing records, prioritizing remediation, and drafting a report |
| In the log analysis, some statistics were inaccurate and some information was incomplete | The application calculates the priority scores. The skill tells the assistant to use them as they are and to check every count, date, and CVE ID |
| Hermes once reported that it had updated a report, but my own check over SSH showed that the file had not changed as expected | Changes appear in the remediation history on the website, so I can check them without relying on the assistant's answer |

In the lab, I corrected the report by refining my instructions and providing verified
statistics. I then checked its contents, size, line count, and modification time.

### Conclusion

AI agents can support system administration and cybersecurity work, but an agent's answer is
not proof that something was done. Clear instructions, controlled tool access, independent
verification, protection of sensitive information, and human oversight are all important.

The two parts cover different needs. The MCP server controls **what the assistant can do
through its tools**, and the Agent Skill describes **how the work should be done**. A skill
alone is only guidance, and tools alone do not give a consistent review or report.

The lab also reinforced the importance of human approval before a record is changed, and of
checking the change in the application. I did both in the
[MCP server tests](docs/mcp-verification.md#retest-after-the-safeguard-passed).

## Running the Application

```bash
source venv/bin/activate
flask run                      # FLASK_APP=run.py is read from .env
```

Then open <http://127.0.0.1:5000>. The database tables are created on startup. Register
an account at `/auth/register`, then log in to open the dashboard. Without a `.env` file,
use `flask --app run.py run`.

If port 5000 is already in use (on a Mac, often by AirPlay Receiver), start the app on
another port, such as 5001 or 5002, and open that port instead:

```bash
flask run --port 5001          # then open http://127.0.0.1:5001
```

### When the app is on a remote server

The app listens only on `127.0.0.1`, which means "this computer". An app started on
the university Dev Box therefore cannot be opened at `127.0.0.1` in a browser on
your own computer. The simplest solution is to clone the repository and run the
app on your own computer:

```bash
git clone https://github.com/Bucey01/finalprojectAdeolaAjayi.git
cd finalprojectAdeolaAjayi
python3.13 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
flask --app run.py run --port 5001
```

Then open <http://127.0.0.1:5001>. If your server accepts SSH connections from
your computer, a tunnel also works:
`ssh -L 5001:127.0.0.1:5001 <username>@<server>`.

Do **not** run development mode with `--host 0.0.0.0`. Debug mode includes an
interactive debugger that can run code, so it must never be reachable from the
network.

To run with debug mode **off**, use the production configuration with a real
secret key (`flask run --no-debug` is not enough, because the development
configuration still sets `DEBUG = True`):

```bash
export FLASK_CONFIG=production
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
flask --app run.py run --host 127.0.0.1 --port 5001
```

Production marks the session cookie `Secure` (HTTPS only). On your own
computer, open <http://localhost:5001>: modern browsers treat `localhost` as
secure and keep the login cookie there. A key generated this way changes on
every start, which logs everyone out; put a fixed key in `.env` to avoid that.

## Testing

```bash
source venv/bin/activate
python -m pytest -v
```

Every test gets its own temporary database file, so the tests never touch
the real database in `instance/`. The shared fixtures and login helpers are in
`tests/conftest.py`. No test contacts NVD: the NVD tests use prepared responses,
including a real one saved in `tests/data/`. There are 235 tests:

| File | Tests | What they cover |
|------|-------|-----------------|
| `tests/test_app.py` | 16 | App factory and configurations, production secret-key checks, pages, navigation, health check, 404 and 500 pages, security headers |
| `tests/test_auth.py` | 36 | Registration and its validation rules, login success and failure, one generic login error, the login limit, case-insensitive usernames, logout (POST only), protected dashboard, safe redirects after login, fresh session on login, cookie flags, deleted users, CSRF rejection, including malformed tokens |
| `tests/test_db.py` | 8 | Table creation, re-running the schema keeps data, the `init-db` command, connection cleanup, passwords stored only as salted hashes, unique usernames, SQL injection attempt treated as plain text |
| `tests/test_nvd.py` | 27 | CVE ID and keyword validation, parsing a real NVD response, choosing the CVSS score, CVEs without a score, newest-first search, optional API key, and every failure message |
| `tests/test_vulnerabilities.py` | 22 | Login and CSRF required, search by ID and keyword, NVD errors shown, import, altered form data ignored, duplicates, missing scores, escaped output, separate lists for each user |
| `tests/test_workflow.py` | 61 | All 25 combinations of old and new status, required notes, default deadlines, overdue rules, history, saving both or neither, filters, access by other users, and upgrading a Phase 3 database |
| `tests/test_priority.py` | 22 | Scores and levels, including exact limits, reasons that add up, dashboard figures, each number matching the list it links to, and the JSON export |
| `tests/test_mcp_server.py` | 43 | The four tools, nothing saved without the user's approval, the Agent Skill naming only tools that exist, filters, changes marked in the history, website rules applied, other users' records out of reach, clear errors, and starting the real server as a separate process |

## Planned Implementation

> This is the original plan, kept unchanged for reference. The
> [Feature Status](#feature-status) table and the "What Was Built" sections describe the
> result. It differs from the plan in these points:
>
> - Searching NVD by **date range** was not built. Search works by CVE ID or keyword.
> - Default deadlines depend on **severity and known exploitation**, not on the priority
>   score. The list can be filtered by overdue items, not by a due date.
> - The prioritization factors and weights were decided in Phase 5.
> - The MCP server got a fourth tool, `get_vulnerability`, and asks the user to approve
>   every change.

### Core Application

1. **User authentication:** registration and login, with passwords stored as
   salted hashes (Werkzeug), never as plain text.
2. **NVD API integration:** fetch CVEs by keyword, CVE ID, or date range from
   the NVD CVE API 2.0, using an optional API key and respecting rate limits.
3. **Local storage:** save tracked CVEs in SQLite so the dashboard works
   without calling the API on every page load.
4. **Search and filter:** by CVE ID, keyword, severity, remediation status, and
   due date.

### Differentiating Features

1. **Remediation status tracking:** every tracked vulnerability moves through
   a defined workflow, for example *Open → In Progress → Mitigated / Resolved*,
   with *Accepted Risk* for vulnerabilities that will not be fixed.
2. **Risk-based prioritization:** a priority score that goes beyond the raw
   CVSS base score (the exact factors and weights will be decided and
   documented in a later phase), used to rank the remediation queue.
3. **Remediation deadlines and overdue identification:** each vulnerability
   gets a due date, which can default to a deadline based on its priority. Any
   vulnerability past its due date that is not resolved is flagged as overdue.
4. **Remediation notes and progress tracking:** time-stamped notes on each
   vulnerability that record actions taken, giving a full remediation history.
5. **Remediation dashboard:** counts by severity (Critical / High / Medium /
   Low), counts by remediation status, overdue items, and the
   highest-priority open vulnerabilities.

### MCP Server (graduate requirement)

A **Model Context Protocol (MCP) server** will let AI assistants such as
Claude work with the tracked vulnerability data through defined tools:

| Planned tool | Purpose |
|--------------|---------|
| Retrieve tracked vulnerabilities | List or look up tracked vulnerabilities, with filters such as status, severity, or overdue |
| Update remediation status | Move a vulnerability to a new remediation status |
| Add remediation note | Add a progress note to a vulnerability's remediation history |

### Agent Skill (graduate requirement)

An **Agent Skill** will give an AI agent reusable, step-by-step instructions
for vulnerability management work. Following the instructor's feedback, it is
built around three reusable steps:

1. **Review vulnerability records:** check each tracked record for complete,
   consistent data (CVE ID, severity, status, due date, notes).
2. **Prioritize remediation:** rank open vulnerabilities with the
   prioritization model, and flag overdue and high-risk items first.
3. **Draft a report:** write a remediation report that summarizes status,
   priorities, overdue items, and recommended next actions.

The Agent Skill is designed to work with the MCP server's tools.

**Used during development, not only at the end.** A first version of the
skill is written in Phase 5, as soon as there are real vulnerability records
and a prioritization model. From then on it is used during development, for
example to review imported records, to check the ranking the prioritization
model produces, and to draft progress reports. Each use is recorded in
`docs/agent-skill-usage.md` with the date, the task, the step used, the
outcome, and any change it led to in the skill or the app.

**Both the MCP server and the Agent Skill are mandatory graduate-level
requirements and will be demonstrated live during the final review.**

### Security Practices

- Secrets kept in environment variables, never in source code
- Parameterized SQL queries to prevent SQL injection
- Server-side input validation
- CSRF-safe forms (done in Phase 2)
- Salted password hashing and session hardening (done in Phase 2)

## Technology Stack

| Component       | Choice                                   |
|-----------------|------------------------------------------|
| Language        | Python 3.13                              |
| Web framework   | Flask 3.1                                |
| Database        | SQLite (Python's built-in `sqlite3`)     |
| External data   | NVD CVE API 2.0 (`requests`)             |
| Configuration   | `python-dotenv` (`.env` file)            |
| Testing         | pytest                                   |
| AI integration  | Agent Skill; MCP server (`mcp` 2.3)      |

## Project Structure

Current structure (Phase 8):

```
finalprojectAdeolaAjayi/
├── app/                      # Flask application package
│   ├── __init__.py           # Application factory: create_app()
│   ├── config.py             # Development / testing / production settings
│   ├── routes.py             # Homepage, dashboard (login required), /health
│   ├── auth.py               # Register, log in, log out, @login_required
│   ├── csrf.py               # CSRF token creation and checking
│   ├── db.py                 # SQLite connection, init_db, `flask init-db`
│   ├── nvd.py                # NVD API client
│   ├── workflow.py           # Remediation rules: statuses, deadlines, overdue
│   ├── priority.py           # Prioritization model
│   ├── cli.py                # `export-vulnerabilities` command for the Agent Skill
│   ├── vulnerabilities.py    # Database functions for tracked CVEs and history
│   ├── vulnerability_routes.py  # Search, import, list, and remediation pages
│   ├── schema.sql            # Tables: users, login_attempts, vulnerabilities, remediation_history
│   ├── errors.py             # 400, 404, and 500 error handlers
│   ├── templates/
│   │   ├── base.html         # Shared layout: navigation, messages, footer
│   │   ├── index.html        # Homepage
│   │   ├── dashboard.html    # Counts, what to fix first, and overdue work
│   │   ├── vulnerabilities/  # Search, list, and detail pages
│   │   ├── auth/             # login.html and register.html
│   │   └── errors/           # 400.html, 404.html, and 500.html
│   └── static/
│       ├── css/style.css     # Responsive styles
│       └── js/               # Empty: the app needs no JavaScript
├── .claude/skills/vulnerability-remediation/SKILL.md  # Agent Skill
├── docs/                     # Agent Skill usage log, verification results
├── instance/                 # SQLite database vuln_tracker.db (git-ignored)
├── tests/
│   ├── conftest.py           # Fixtures: app, client, temp database, login helpers
│   ├── test_app.py           # App, pages, errors, headers
│   ├── test_auth.py          # Registration, login, sessions, CSRF
│   ├── test_db.py            # Database setup and password storage
│   ├── test_nvd.py           # NVD client (no network needed)
│   ├── test_vulnerabilities.py  # Search, import, and tracked list
│   ├── test_workflow.py      # Remediation workflow, deadlines, history
│   ├── test_priority.py      # Prioritization, dashboard, JSON export
│   ├── test_mcp_server.py    # MCP server
│   └── data/                 # Saved NVD response used by the tests
├── venv/                     # Python virtual environment (git-ignored)
├── run.py                    # Entry point for `flask run`
├── mcp_server.py             # MCP server: tools for AI assistants
├── .mcp.json                 # Tells Claude Code how to start the MCP server
├── .env.example              # Template for environment variables (committed)
├── .env                      # Real secrets (you create it; git-ignored)
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

You need **Python 3.11 or later** (developed with 3.13) and Git. Check with
`python3 --version`.

```bash
# 1. Download the code
git clone https://github.com/Bucey01/finalprojectAdeolaAjayi.git
cd finalprojectAdeolaAjayi

# 2. Create and activate a virtual environment (it must be named venv)
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your local configuration
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
# Open .env and replace change-me after SECRET_KEY= with the key printed above.
# NVD_API_KEY is optional.
```

**Keep the key secret.** Do not share it, show it in screenshots or recordings, or commit
`.env` to GitHub. `.gitignore` already excludes `.env`.

An NVD API key is free: <https://nvd.nist.gov/developers/request-an-api-key>.

Next steps:

- Start the app: [Running the Application](#running-the-application)
- Run the tests: [Testing](#testing)
- Connect Claude Code to the MCP server: [Phase 6, Setting it up](#setting-it-up)
- Use the Agent Skill with the MCP server: [Phase 7](#agent-skill-connected-to-the-mcp-server)
- Deploy it: [Phase 8](#phase-8-what-was-built)

## Security Notes

The following are excluded from Git by `.gitignore`:

- `.env` and other secret files (passwords, API keys, the Flask secret key)
- SQLite database files (`*.db`, `*.sqlite*`, and the `instance/` folder)
- Virtual environments (`venv/`, `.venv/`, `env/`)
- Python caches, logs, and editor files

Only `.env.example`, which holds placeholder values, is committed.

### Final security review (Phase 9)

On December 9, 2026, I had Claude Code review the code, check the packages with
`pip-audit`, and scan the whole Git history for secrets.

- **Fixed:** a CSRF token with non-ASCII characters, such as `é`, caused a server error
  instead of being refused. It is now refused with 400 Bad Request. A test covers it, and
  the fix is deployed.
- **Packages:** `pip-audit` found no known vulnerabilities on that date.
- **Git history:** no `.env`, database, or key files, and no production secrets were
  detected. The only matches were the test password and the testing-only key.

### Known limitations

These are accepted within the scope of this academic project and are documented instead
of fixed. They should be addressed before any enterprise production use:

1. **Usernames can be discovered.** Registration says when a name is taken, and a failed
   login is faster for an unknown username (about 4 ms) than for a real one (about 49 ms),
   because only real passwords are checked. Knowing a username does not give access: the
   login limit allows 5 attempts per 15 minutes, and passwords have at least 12 characters.
2. **A copied session cookie works until it expires.** Flask keeps the session in a signed
   cookie, so logging out cannot cancel a copy taken earlier. The cookie expires after 2
   hours and is sent only over HTTPS, hidden from scripts, and not sent by other sites.
   Server-side sessions would fix this, but were too large a change at the end.
3. **No limit on registrations or NVD searches.** Registration is open so that the site can
   be reviewed. Without an NVD API key, all users share NVD's limit of about 5 requests per
   30 seconds, so one heavy user can delay searches for others. A free key raises it to 50.
4. **The login limit can block a user.** Anyone who enters a user's name with wrong
   passwords can block that user for 15 minutes, and repeat it.
5. **The MCP server's approval has limits.** A Claude Code hook could answer the approval
   form automatically, and an assistant that may run shell commands could open the
   database file directly. See [Phase 6 security](#security).

## Development Phases

| Phase | Description                                                        | Status      |
|-------|--------------------------------------------------------------------|-------------|
| 0     | Project structure, environment, documentation                      | ✅ Complete  |
| 1     | Flask app factory, configuration, pages, error handling, tests     | ✅ Complete  |
| 2     | SQLite schema and user authentication                              | ✅ Complete  |
| 3     | NVD API client and data import                                     | ✅ Complete  |
| 4     | Remediation workflow: status, deadlines, overdue detection, notes  | ✅ Complete  |
| 5     | Risk-based prioritization, remediation dashboard, first Agent Skill version | ✅ Complete  |
| 6     | MCP server (retrieve vulnerabilities, update status, add notes)    | ✅ Complete  |
| 7     | Agent Skill connected to the MCP tools, refined from its use log   | ✅ Complete  |
| 8     | Public deployment on PythonAnywhere                                | ✅ Complete  |
| 9     | Testing, security review, final documentation, live demo prep      | ✅ Complete  |

**Checkpoint before Phase 3:** test NVD API connectivity and SQLite
persistence on PythonAnywhere (see [Deployment decision](#deployment-decision)).

**From Phase 5 on:** use the Agent Skill during development and record each
use in `docs/agent-skill-usage.md`.

## AI Usage

I developed this project with **Claude Code**, Anthropic's AI coding assistant that runs
in the terminal. Most of the code was written by Claude Code, not typed by me. This
section separates what Claude Code did from what I did myself. The
[phase-by-phase record](#phase-by-phase-record) below gives the details.

### What AI Assisted With

- **Code:** from my written requirements, Claude Code wrote most of the code: the Flask
  application, authentication and CSRF protection, the NVD client, the remediation
  workflow, the prioritization model and dashboard, the MCP server, the login limit and
  HTTPS header for deployment, and the CSRF fix from the final security review.
- **Tests:** Claude Code wrote the 235 automated tests and ran them before each commit.
- **Agent Skill:** Claude Code wrote the first version of `SKILL.md`, connected it to the
  MCP tools, and made the changes that my testing called for.
- **Designs for my approval:** Claude Code proposed the workflow rules, the default
  deadlines, the prioritization weights, and the deployment plan.
- **Investigation:** before writing code, it queried the live NVD API and read the interface
  of the installed MCP package. In Phase 9, it reviewed the code's security and found the
  CSRF error.
- **Checks on the university Dev Box:** test runs, trial runs of the deployment scripts,
  fresh-clone tests, secret scans before commits, and some read-only requests to the
  live site. It had no access to my PythonAnywhere account.
- **Documentation drafts:** Claude Code drafted this README and the files in `docs/`, using
  the results I reported.

### What I Did

- **Planning:** I wrote the project outline and requirements. I chose the topic, the NVD
  API, Flask, and the features, following my instructor's feedback. My reasons are in
  [Why the NVD API and Flask](#why-the-nvd-api-and-flask).
- **Hermes Lab:** the Hermes Lab work and its findings are my own, from an earlier course
  assignment. They confirmed the design with both an MCP server and an Agent Skill (see
  [Why Both an MCP Server and an Agent Skill](#why-both-an-mcp-server-and-an-agent-skill)).
- **Decisions and approval:** I reviewed and approved each phase and every change before it
  was committed, and I pushed every commit to GitHub myself. I made the deployment
  decisions: replacing the test app, open registration, a separate production database,
  and keeping the MCP server local.
- **Manual testing:** I checked the pages in a browser on my Mac from Phase 3 on, tested the
  MCP server in Claude Code on my Mac (the [five checks](docs/mcp-verification.md) and the
  retests), and repeated the fresh-clone test on my Mac.
- **Deployment:** I ran the [PythonAnywhere feasibility checks](docs/deployment-verification.md)
  and every deployment step myself: the backup, installation, production secret key
  (created without displaying it), database, WSGI file, and Web tab settings. I checked
  HTTPS, the headers, and the cookie from the Mac Terminal, did the public tests in
  Chrome, and redeployed the CSRF fix.
- **Agent Skill use:** I ran `/vulnerability-remediation` myself for Uses 2 and 3 in the
  [usage log](docs/agent-skill-usage.md). Claude Code ran Use 1 while writing the skill.

### What I Changed or Improved

- **Approval moved into code:** in Phase 7, I asked Claude to add a note, and it saved the
  note without asking me, because the approval step existed only as written instructions.
  I treated this as a [failed test](docs/mcp-verification.md#failed-test-a-note-was-saved-without-approval-2026-12-08),
  asked for an investigation, and had the approval moved into the MCP server's code.
- **Stricter skill rule:** in a retest, when Claude could not reach a second test user's
  records, it suggested other ways to get them. I did not authorize that, and had the skill
  changed to stop without suggesting workarounds. The
  [repeated check](docs/mcp-verification.md#check-5-repeated-passed) passed.
- **New skill checks:** my report in Use 2 led to two new checks in `SKILL.md`, for repeated
  notes and for closing notes without proof. Use 3 confirmed that they worked.
- **Security decisions:** I approved the CSRF fix, kept the NVD API key optional, and decided
  which review findings to document as
  [known limitations](#known-limitations) for this academic project.
- **Documentation accuracy:** I reviewed the drafts and asked for corrections, so that
  results are described exactly as tested, work is credited to Claude Code where it wrote
  it, and simulated remediation is clearly labelled.

### How I Verified AI-Generated Work

- **Automated tests:** before each commit, Claude Code showed me the test results, the exact
  files to be committed, and a scan for secrets, database files, and the virtual
  environment. All 235 tests pass.
- **My own tests:** I did not rely on Claude's reports alone. I tested each feature in a
  browser on my Mac, the MCP server in Claude Code, and the public site in Chrome. The
  results are in [MCP verification](docs/mcp-verification.md) and
  [deployment verification](docs/deployment-verification.md), including the test that
  failed.
- **Independent checks of AI actions:** when the MCP server or the skill reported a
  result, I checked the records in the application. In Use 3, the report matched the
  records in the browser, and nothing was changed.
- **Fresh clone:** the project was installed from GitHub with only the README's setup steps,
  by Claude Code on the Dev Box and by me on my Mac. All tests passed on both.
- **Security review:** I reviewed Claude Code's findings, approved the fix, and tested it on
  the public site after redeploying.
- **Lesson from the Hermes Lab:** an AI agent's answer is not proof that something happened.
  Instructions guide an assistant, but a safeguard has to be in code, and results have to
  be checked independently.
- **Process and responsibility:** work was done one phase at a time, and Claude Code
  committed only after my approval. Separate projects on the same server, such as Mini
  Project 6, were not touched. I reviewed, tested, and understand all generated code
  before accepting it.

### Phase-by-phase record

- **Phase 0:** Claude Code created the folder structure, the virtual
  environment, `requirements.txt`, `.gitignore`, `.env.example`, and this
  README, and checked that the environment works. It then updated the README
  with the instructor feedback and the planned implementation.
- **Phase 1:** from my written requirements, Claude Code wrote the
  application factory, the three configurations and the production
  secret-key check, the routes, templates, CSS, error pages, health check,
  security headers, and the pytest suite. It ran the tests, started the app
  to check each route in a real server, confirmed that production refuses
  placeholder keys, and updated this README.
- **Phase 2:** Claude Code wrote the SQLite setup, registration, login,
  logout, password hashing, form validation, CSRF protection, session
  handling, and the login-protected dashboard, plus 36 new tests. Its tests
  caught one bug in its own code (the `init-db` command ran without an
  application context), which it fixed. It then ran the full register, log in,
  and log out flow against a live server with a throwaway database.
- **Phase 3.1:** Claude Code first queried the live NVD API to see its real
  responses. That showed that keyword results come oldest first, that an
  invalid API key returns 404, and that not every entry under `metrics` is a
  CVSS score. It then wrote the NVD client and 27 tests around those findings
  and checked the client with live lookups.
- **Phase 3.2:** Claude Code wrote the `vulnerabilities` table, the database
  functions, the search, import, and list pages, and 22 tests. It chose
  separate lists for each user and explained why for my review. It also
  fixed the login redirect from Phase 2: a logged-out form submission would
  have led to an error page after login. It then searched and imported a real
  CVE on a live server with a throwaway database. I then cloned the repository on
  my Mac and checked the pages in a browser.
- **Phase 4:** Claude Code proposed and wrote the workflow rules, default
  deadlines, history, filters, database upgrade, and 61 tests. While reviewing its
  own code, it suspected that a missing vulnerability would cause a server error.
  Its tests confirmed this, and it fixed the code to show the 404 page. It also
  upgraded a real Phase 3 database to check that no data was lost. I checked the
  pages in a browser on my Mac.
- **Phase 5:** Claude Code proposed the prioritization weights and wrote the model,
  the dashboard, the JSON export, 22 tests, and the first version of the Agent
  Skill. It then followed the skill on sample records, found that one review rule
  missed the most urgent vulnerability, and corrected it. I checked the pages in a
  browser on my Mac and then used the skill myself. That led to more improvements,
  which are in the [usage log](docs/agent-skill-usage.md).
- **Phase 6:** Claude Code read the interface of the installed MCP package, because its
  current major version differs from older examples. It then wrote the MCP server and
  23 tests. It also installed and tested a clean copy of the project, and called the
  tools on sample records with simulated remediation. I then tested the server in Claude
  Code on my Mac, and all [five checks](docs/mcp-verification.md) passed.
- **Phase 7:** Claude Code connected the Agent Skill to the MCP server and added rules for
  asking permission before a change. It noticed that the server did not say whose records
  it returned, which could have led to a report about the wrong user, and fixed this.
  When I tested adding a note, Claude saved it without asking me. The safeguard had only
  been planned as written instructions. I asked for an investigation, and Claude Code moved
  the approval into the server's code and added tests for it. I then repeated the test on
  my Mac with auto mode on, and all five
  [retest checks](docs/mcp-verification.md#retest-after-the-safeguard-passed) passed. In
  one of them, Claude suggested other ways to get another user's records. I did not
  authorize that, and asked for a stricter rule in the skill. I repeated
  [that check](docs/mcp-verification.md#check-5-repeated-passed) with the new rule, and
  Claude stopped without suggesting anything.
- **Phase 8:** Claude Code proposed the deployment plan, wrote the login limit, the HTTPS
  header, and 8 tests, and gave me the commands for each step. It ran its own commands only
  on the university Dev Box: the tests, trial runs of the deployment scripts, the commits I
  approved, and some read-only requests to the live site. In a trial run of the WSGI file, it
  found that `.env` might not be found from another folder, and added the exact location.
  It had no access to my PythonAnywhere account. I ran the backup, installation, secret key,
  database, and WSGI commands in the PythonAnywhere Bash console, and changed the settings in
  its Web tab. I checked HTTPS, the headers, and the cookie in the Mac Terminal, and did the
  other public tests in Chrome. Claude Code wrote the documentation from the results I reported.
- **Phase 9:** Claude Code reviewed the security of the code and found the
  CSRF error, which I approved fixing. It wrote the fix and its test. I redeployed it on
  PythonAnywhere and tested it in public. Claude Code tested a fresh clone on the Dev Box,
  and I repeated the test on my Mac. Claude Code then updated this README with the
  findings, the known limitations, and the setup gaps the fresh-clone tests showed, for my
  review. I ran the Agent Skill a final time with the MCP server (Use 3 in the
  [usage log](docs/agent-skill-usage.md)), and Claude Code recorded my results. Claude Code
  prepared a private walkthrough script and submission checklist from the project's
  documentation, and reorganized this section under the four AI Usage headings. I reviewed
  both, then recorded, reviewed, and saved the narrated walkthrough myself. The recording
  is submitted separately, with the repository and deployment links.

## Author

Adeola Ajayi
