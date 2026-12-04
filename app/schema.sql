-- Database schema. Phase 2: user accounts only.
-- Vulnerability and remediation tables are added in later phases.
-- CREATE TABLE IF NOT EXISTS makes this safe to run more than once.

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE COLLATE NOCASE,  -- "Alice" and "alice" are the same user
    password_hash TEXT    NOT NULL,                        -- never the plain-text password
    created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);
