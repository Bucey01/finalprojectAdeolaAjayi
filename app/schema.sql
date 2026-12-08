-- Database schema: user accounts, the vulnerabilities each user tracks, and
-- the remediation history of each vulnerability.
-- CREATE TABLE IF NOT EXISTS makes this safe to run more than once.

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE COLLATE NOCASE,  -- "Alice" and "alice" are the same user
    password_hash TEXT    NOT NULL,                        -- never the plain-text password
    created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS vulnerabilities (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    cve_id          TEXT    NOT NULL,
    description     TEXT    NOT NULL,
    severity        TEXT    NOT NULL,            -- CRITICAL, HIGH, MEDIUM, LOW, NONE, or UNKNOWN
    cvss_score      REAL,                        -- NULL when the CVE has no score yet
    cvss_version    TEXT,
    published       TEXT    NOT NULL,            -- YYYY-MM-DD
    known_exploited INTEGER NOT NULL DEFAULT 0,  -- 1 if CISA lists it as exploited
    imported_at     TEXT    NOT NULL DEFAULT (datetime('now')),
    status          TEXT    NOT NULL DEFAULT 'Open'
        CHECK (status IN ('Open', 'In Progress', 'Mitigated', 'Resolved', 'Accepted Risk')),
    due_date        TEXT,                        -- YYYY-MM-DD, always set on import
    UNIQUE (user_id, cve_id)                     -- a user tracks each CVE only once
);

-- One row for every status change, deadline change, or note. Rows are only
-- ever added, so this is a complete record of the remediation work.
CREATE TABLE IF NOT EXISTS remediation_history (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    vulnerability_id INTEGER NOT NULL REFERENCES vulnerabilities (id) ON DELETE CASCADE,
    action           TEXT    NOT NULL,             -- what happened, written by the app
    note             TEXT    NOT NULL DEFAULT '',  -- what the user wrote, if anything
    created_at       TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Recent failed logins, used to slow down password guessing. Rows older than
-- the waiting time are deleted. No passwords or IP addresses are stored.
CREATE TABLE IF NOT EXISTS login_attempts (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    username     TEXT    NOT NULL COLLATE NOCASE,  -- as typed; the user may not exist
    attempted_at TEXT    NOT NULL DEFAULT (datetime('now'))
);
