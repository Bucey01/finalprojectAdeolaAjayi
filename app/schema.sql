-- Database schema: user accounts and the vulnerabilities each user tracks.
-- Remediation data is added in a later phase.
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
    UNIQUE (user_id, cve_id)                     -- a user tracks each CVE only once
);
