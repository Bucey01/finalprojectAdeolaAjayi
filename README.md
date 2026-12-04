# Cybersecurity Vulnerability Tracking Dashboard

A Flask web application for tracking and remediating software vulnerabilities
(CVEs). It pulls vulnerability data from the **National Vulnerability Database
(NVD) API**, stores it in a local **SQLite** database, ranks vulnerabilities
by risk, and tracks each one through a remediation workflow with deadlines,
notes, and progress status.

> **Current status:** Phase 0 (project setup) is complete. No application
> features have been built yet. Everything under
> [Planned Implementation](#planned-implementation) is **planned, not built**.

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

## Feature Status

| Feature | Status |
|---------|--------|
| Project structure, virtual environment, dependencies | ✅ Completed (Phase 0) |
| `.gitignore` protection for secrets, databases, and the venv | ✅ Completed (Phase 0) |
| `.env.example` configuration template | ✅ Completed (Phase 0) |
| Flask app factory, configuration, SQLite schema | ⏳ Planned |
| User authentication | ⏳ Planned |
| NVD API integration | ⏳ Planned |
| Remediation status tracking | ⏳ Planned |
| Risk-based prioritization | ⏳ Planned |
| Remediation deadlines and overdue identification | ⏳ Planned |
| Remediation notes and progress tracking | ⏳ Planned |
| Severity and remediation-status dashboard | ⏳ Planned |
| MCP server (graduate requirement) | ⏳ Planned |
| Agent Skill (graduate requirement) | ⏳ Planned |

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
for vulnerability management work:

- reviewing vulnerability records,
- prioritizing vulnerabilities,
- identifying overdue or high-risk items,
- drafting remediation reports.

The Agent Skill is designed to work with the MCP server's tools.

**Both the MCP server and the Agent Skill are mandatory graduate-level
requirements and will be demonstrated live during the final review.**

### Security Practices

- Secrets kept in environment variables, never in source code
- Parameterized SQL queries to prevent SQL injection
- Server-side input validation
- CSRF-safe forms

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

Current structure (Phase 0):

```
finalprojectAdeolaAjayi/
├── app/                  # Flask application package
│   ├── __init__.py       # Placeholder; application factory comes in Phase 1
│   ├── templates/        # Jinja2 HTML templates
│   └── static/
│       ├── css/          # Stylesheets
│       └── js/           # Client-side scripts
├── docs/                 # Project documentation
├── instance/             # SQLite database lives here (git-ignored)
├── tests/                # pytest test suite
├── venv/                 # Python virtual environment (git-ignored)
├── .env.example          # Template for environment variables (committed)
├── .env                  # Real secrets (you create it; git-ignored)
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
# Edit .env: set SECRET_KEY and (optionally) NVD_API_KEY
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
| 1     | Flask app factory, configuration, SQLite schema                    | Not started |
| 2     | User authentication                                                | Not started |
| 3     | NVD API client and data import                                     | Not started |
| 4     | Remediation workflow: status, deadlines, overdue detection, notes  | Not started |
| 5     | Risk-based prioritization and remediation dashboard                | Not started |
| 6     | MCP server (retrieve vulnerabilities, update status, add notes)    | Not started |
| 7     | Agent Skill (review, prioritize, flag overdue, draft reports)      | Not started |
| 8     | Testing, security review, final documentation, live demo prep      | Not started |

## Use of Claude Code

This project is developed with help from **Claude Code**, Anthropic's AI
coding assistant that runs in the terminal. How it is used:

- **Phase 0:** Claude Code created the folder structure, the virtual
  environment, `requirements.txt`, `.gitignore`, `.env.example`, and this
  README, and checked that the environment works. It then updated the README
  with the instructor feedback and the planned implementation.
- **Process:** work is done one phase at a time. I review each phase's output
  before moving on, and I make all commits and pushes to GitHub myself after
  that review.
- **Responsibility:** I review, test, and understand all generated code before
  I accept it. Design decisions follow my approved project outline and my
  instructor's feedback.

## Author

Adeola Ajayi
