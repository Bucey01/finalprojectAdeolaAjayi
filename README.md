# Cybersecurity Vulnerability Tracking Dashboard

A Flask web application for tracking and remediating software vulnerabilities
(CVEs). It pulls vulnerability data from the **National Vulnerability Database
(NVD) API**, stores it in a local **SQLite** database, ranks vulnerabilities
by risk, and tracks each one through a remediation workflow with deadlines,
notes, and progress status.

> **Current status:** Phases 1 to 3 are complete. Users can register, log in,
> search live NVD data by CVE ID or keyword, and import CVEs into their own
> tracked list. The dashboard still shows placeholder statistics. Features
> marked ⏳ in the table below and under
> [Planned Implementation](#planned-implementation) are **not built yet**.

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

## Instructor Feedback

The instructor **approved the project outline**, with this feedback:

> Several classmates are also building NVD vulnerability dashboards. To set
> this project apart, consider adding a **remediation-status workflow**, a
> **prioritization model**, or a **defined asset inventory**.

### How this project responds

This project differentiates itself by focusing on **what happens after a
vulnerability is found**: prioritizing it and tracking its remediation. It
adopts the remediation-status workflow and the prioritization model:

| # | Differentiator | Instructor recommendation it addresses |
|---|----------------|----------------------------------------|
| 1 | Vulnerability remediation status tracking | Remediation-status workflow |
| 2 | Risk-based vulnerability prioritization | Prioritization model |
| 3 | Remediation deadlines and overdue vulnerability identification | Remediation-status workflow |
| 4 | Remediation notes and progress tracking | Remediation-status workflow |
| 5 | Dashboard summarizing vulnerability severity and remediation status | Remediation-status workflow and prioritization model |

A standard NVD dashboard only *displays* CVE data. This application turns
that data into a **managed remediation workflow**.

### Final project requirements (Week 13 and Week 15 instructions)

The Week 13 and Week 15 final project instructions and the instructor's
feedback set these requirements, which this plan follows:

| Requirement | Where it is in the plan |
|-------------|-------------------------|
| Differentiate through a **remediation-status workflow** | Phase 4 |
| Differentiate through a **prioritization model** | Phase 5 |
| An **Agent Skill** with reusable steps: **review vulnerability records**, **prioritize remediation**, and **draft a report** | First version in Phase 5, connected to the MCP server in Phase 7 |
| The Agent Skill is **used during development** and that use is **documented** | Phases 5 to 9, recorded in `docs/agent-skill-usage.md` |
| Graduate students **deploy the application on a public server** (no specific host required) | Phase 8 |

### Deployment decision

- **Preferred host: PythonAnywhere.** This choice is only confirmed once two
  checks pass on the PythonAnywhere account:
  1. **NVD API connectivity:** the app can reach
     `https://services.nvd.nist.gov` from PythonAnywhere. Some hosting plans
     restrict outbound internet access, so this must be tested, not assumed.
  2. **Persistent SQLite storage:** the database file survives app reloads
     and restarts.

  These checks will be run before the NVD client is built (before Phase 3),
  so a different host can be chosen early if either check fails.

  *Update, December 7, 2026:* the NVD check passed. The SQLite file survived a
  new console session and a web app reload; a later-day check is still
  pending. Local development continues meanwhile, because a failure would
  change the host, not the features.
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
| pytest test suite (100 tests) | ✅ Completed so far |
| Search and filter within the tracked list | ⏳ Planned |
| Remediation status tracking | ⏳ Planned |
| Risk-based prioritization | ⏳ Planned |
| Remediation deadlines and overdue identification | ⏳ Planned |
| Remediation notes and progress tracking | ⏳ Planned |
| Severity and remediation-status dashboard | ⏳ Planned |
| MCP server (graduate requirement) | ⏳ Planned |
| Agent Skill: review records, prioritize remediation, draft a report (graduate requirement) | ⏳ Planned |
| Agent Skill usage log (`docs/agent-skill-usage.md`) | ⏳ Planned |
| Public deployment (preferred: PythonAnywhere) | ⏳ Planned |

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
| `/dashboard` | Dashboard layout. Severity counts, status counts, overdue list, and top-priority list are **clearly labeled placeholders**. | `app/templates/dashboard.html` |
| `/health` | JSON health check: `{"service": "vulnerability-dashboard", "status": "ok"}` | `app/routes.py` |
| any unknown URL | Custom 404 page | `app/templates/errors/404.html` |
| server error | Custom 500 page that never shows error details | `app/templates/errors/500.html` |

Every page extends `app/templates/base.html`, which holds the navigation bar
and footer. `app/static/css/style.css` is mobile-first: one column on phones,
two on tablets, four on wide screens.

### Security headers

Every response carries:

- `X-Content-Type-Options: nosniff`: stops the browser from guessing file types
- `X-Frame-Options: DENY`: stops other sites from framing the app (clickjacking)
- `Referrer-Policy: strict-origin-when-cross-origin`: limits what URLs leak to other sites
- `Content-Security-Policy: default-src 'self'`: the browser only loads scripts, styles, and images from this app, which blocks most injected content. For this reason the templates use no inline styles or scripts.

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
  in real attacks. This is planned as an input to the prioritization model.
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

- **Each user has a separate list.** The app will be public with open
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

## Running the Application

```bash
source venv/bin/activate
flask run                      # FLASK_APP=run.py is read from .env
```

The database tables are created on startup. Register an account at
`/auth/register`, then log in to open the dashboard.

Then open <http://127.0.0.1:5000>. Without a `.env` file, use
`flask --app run.py run`.

### On the university development server

The server only listens on `127.0.0.1` (the server itself), so reach it from
your own computer through an SSH tunnel:

```bash
# On your own computer:
ssh -L 5000:127.0.0.1:5000 <username>@<dev-server-address>

# Then, inside that SSH session:
cd ~/finalprojectAdeolaAjayi
source venv/bin/activate
flask --app run.py run
```

Now open <http://127.0.0.1:5000> in the browser on your own computer.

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

Production marks the session cookie `Secure` (HTTPS only). Through the SSH
tunnel, open <http://localhost:5001>: modern browsers treat `localhost` as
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
including a real one saved in `tests/data/`. There are 100 tests:

| File | Tests | What they cover |
|------|-------|-----------------|
| `tests/test_app.py` | 15 | App factory and configurations, production secret-key checks, pages, navigation, health check, 404 and 500 pages, security headers |
| `tests/test_auth.py` | 28 | Registration and its validation rules, login success and failure, one generic login error, case-insensitive usernames, logout (POST only), protected dashboard, safe redirects after login, fresh session on login, cookie flags, deleted users, CSRF rejection |
| `tests/test_db.py` | 8 | Table creation, re-running the schema keeps data, the `init-db` command, connection cleanup, passwords stored only as salted hashes, unique usernames, SQL injection attempt treated as plain text |
| `tests/test_nvd.py` | 27 | CVE ID and keyword validation, parsing a real NVD response, choosing the CVSS score, CVEs without a score, newest-first search, optional API key, and every failure message |
| `tests/test_vulnerabilities.py` | 22 | Login and CSRF required, search by ID and keyword, NVD errors shown, import, altered form data ignored, duplicates, missing scores, escaped output, separate lists for each user |

## Planned Implementation

> Everything in this section is **planned** and has **not been built yet**.
> Details may change during development. This README will be updated as each
> feature is completed.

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
| AI integration  | MCP server and Agent Skill (planned)     |

## Project Structure

Current structure (Phase 3):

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
│   ├── vulnerabilities.py    # Database functions for tracked CVEs
│   ├── vulnerability_routes.py  # Search, import, and list pages
│   ├── schema.sql            # Table definitions (users, vulnerabilities)
│   ├── errors.py             # 400, 404, and 500 error handlers
│   ├── templates/
│   │   ├── base.html         # Shared layout: navigation, messages, footer
│   │   ├── index.html        # Homepage
│   │   ├── dashboard.html    # Dashboard with placeholder statistics
│   │   ├── vulnerabilities/  # search.html, index.html, shared CVE details
│   │   ├── auth/             # login.html and register.html
│   │   └── errors/           # 400.html, 404.html, and 500.html
│   └── static/
│       ├── css/style.css     # Responsive styles
│       └── js/               # Client-side scripts (none yet)
├── docs/                     # Project documentation
├── instance/                 # SQLite database vuln_tracker.db (git-ignored)
├── tests/
│   ├── conftest.py           # Fixtures: app, client, temp database, login helpers
│   ├── test_app.py           # App, pages, errors, headers
│   ├── test_auth.py          # Registration, login, sessions, CSRF
│   ├── test_db.py            # Database setup and password storage
│   ├── test_nvd.py           # NVD client (no network needed)
│   ├── test_vulnerabilities.py  # Search, import, and tracked list
│   └── data/                 # Saved NVD response used by the tests
├── venv/                     # Python virtual environment (git-ignored)
├── run.py                    # Entry point for `flask run`
├── .env.example              # Template for environment variables (committed)
├── .env                      # Real secrets (you create it; git-ignored)
├── .gitignore
├── requirements.txt
└── README.md
```

Folders for the MCP server and the Agent Skill will be added in their phases.

## Setup

```bash
# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create your local configuration
cp .env.example .env
# Edit .env: set SECRET_KEY and (optionally) NVD_API_KEY.
# Generate a strong SECRET_KEY with:
python -c "import secrets; print(secrets.token_hex(32))"
```

An NVD API key is free: <https://nvd.nist.gov/developers/request-an-api-key>.

## Security Notes

The following are excluded from Git by `.gitignore`:

- `.env` and other secret files (passwords, API keys, the Flask secret key)
- SQLite database files (`*.db`, `*.sqlite*`, and the `instance/` folder)
- Virtual environments (`venv/`, `.venv/`, `env/`)
- Python caches, logs, and editor files

Only `.env.example`, which holds placeholder values, is committed.

## Development Phases

| Phase | Description                                                        | Status      |
|-------|--------------------------------------------------------------------|-------------|
| 0     | Project structure, environment, documentation                      | ✅ Complete  |
| 1     | Flask app factory, configuration, pages, error handling, tests     | ✅ Complete  |
| 2     | SQLite schema and user authentication                              | ✅ Complete  |
| 3     | NVD API client and data import                                     | ✅ Complete  |
| 4     | Remediation workflow: status, deadlines, overdue detection, notes  | Not started |
| 5     | Risk-based prioritization, remediation dashboard, first Agent Skill version | Not started |
| 6     | MCP server (retrieve vulnerabilities, update status, add notes)    | Not started |
| 7     | Agent Skill connected to the MCP tools, refined from its use log   | Not started |
| 8     | Public deployment (preferred: PythonAnywhere)                      | Not started |
| 9     | Testing, security review, final documentation, live demo prep      | Not started |

**Checkpoint before Phase 3:** test NVD API connectivity and SQLite
persistence on PythonAnywhere (see [Deployment decision](#deployment-decision)).

**From Phase 5 on:** use the Agent Skill during development and record each
use in `docs/agent-skill-usage.md`.

## Use of Claude Code

This project is developed with help from **Claude Code**, Anthropic's AI
coding assistant that runs in the terminal. How it is used:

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
  CVE on a live server with a throwaway database.
- **Review checks:** before each commit, Claude Code shows the tests, the
  exact files to be committed, and a scan for secrets, database files, and the
  virtual environment. It also confirmed that the separate Mini Project 6 site
  on the same server was not touched.
- **Process:** work is done one phase at a time. I review each phase's output
  before moving on. Claude Code commits only after I approve, and I push to
  GitHub myself.
- **Responsibility:** I review, test, and understand all generated code before
  I accept it. Design decisions follow my approved project outline and my
  instructor's feedback.

## Author

Adeola Ajayi
