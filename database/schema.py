"""Database schema creation and seed data."""

import hashlib
from datetime import datetime

from database.connection import db_session


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    role            TEXT NOT NULL CHECK(role IN ('admin', 'security')),
    full_name       TEXT NOT NULL,
    is_active       INTEGER NOT NULL DEFAULT 1,
    created_at      TEXT NOT NULL,
    last_login      TEXT
);

CREATE TABLE IF NOT EXISTS people (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    gate_pass_id    TEXT NOT NULL UNIQUE,
    first_name      TEXT NOT NULL,
    last_name       TEXT NOT NULL,
    middle_initial  TEXT,
    plate_number    TEXT,
    tribe_leader    TEXT,
    address         TEXT,
    photo_path      TEXT,
    status          TEXT NOT NULL DEFAULT 'active'
                    CHECK(status IN ('active', 'expired', 'suspended')),
    qr_code_path    TEXT,
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL,
    imported_from   TEXT
);

CREATE TABLE IF NOT EXISTS scan_history (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    gate_pass_id    TEXT,
    person_name     TEXT,
    scan_date       TEXT NOT NULL,
    scan_time       TEXT NOT NULL,
    scan_datetime   TEXT NOT NULL,
    status          TEXT NOT NULL
                    CHECK(status IN ('valid', 'invalid', 'expired', 'suspended')),
    scanner_type    TEXT NOT NULL DEFAULT 'camera'
                    CHECK(scanner_type IN ('camera', 'usb', 'manual')),
    scanned_by      INTEGER,
    notes           TEXT,
    FOREIGN KEY (scanned_by) REFERENCES users(id)
);

CREATE INDEX IF NOT EXISTS idx_people_gate_pass_id ON people(gate_pass_id);
CREATE INDEX IF NOT EXISTS idx_people_last_name ON people(last_name);
CREATE INDEX IF NOT EXISTS idx_people_plate ON people(plate_number);
CREATE INDEX IF NOT EXISTS idx_people_tribe_leader ON people(tribe_leader);
CREATE INDEX IF NOT EXISTS idx_scan_history_datetime ON scan_history(scan_datetime);
CREATE INDEX IF NOT EXISTS idx_scan_history_gate_pass_id ON scan_history(gate_pass_id);
"""


def initialize_database() -> None:
    """Create all tables and seed default users if the database is new."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with db_session() as conn:
        conn.executescript(SCHEMA_SQL)

        existing = conn.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()["cnt"]
        if existing == 0:
            default_users = [
                ("admin", _hash_password("admin123"), "admin", "System Administrator", now),
                ("guard", _hash_password("guard123"), "security", "Security Guard", now),
            ]
            conn.executemany(
                """
                INSERT INTO users (username, password_hash, role, full_name, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                default_users,
            )


def reset_database() -> None:
    """Drop and recreate all tables (for development only)."""
    with db_session() as conn:
        conn.executescript(
            """
            DROP TABLE IF EXISTS scan_history;
            DROP TABLE IF EXISTS people;
            DROP TABLE IF EXISTS users;
            """
        )
    initialize_database()
