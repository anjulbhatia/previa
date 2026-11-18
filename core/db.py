"""Local SQLite store for cases, users and notes.

The analytics/ML path reads the synthetic CSVs; this database is only the
operational store behind the case-tracking UI, the API CRUD endpoints and the
MCP CRUD tools. It is intentionally small and uses the Python standard library.

The Next.js app uses Drizzle ORM against the same SQLite file (see
``web/src/db/schema.ts``).
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from core import config
from core.utils import utc_now_iso

# --------------------------------------------------------------------------- #
# Domain vocabularies (single source of truth; mirror schemas + web types)
# --------------------------------------------------------------------------- #
USER_ROLES = {"admin", "practitioner", "viewer"}
CASE_STATUSES = {"open", "in_review", "scheduled", "closed"}
CASE_PRIORITIES = {"low", "moderate", "high"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL DEFAULT 'viewer'
        CHECK (role IN ('admin', 'practitioner', 'viewer')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id TEXT NOT NULL,
    title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open'
        CHECK (status IN ('open', 'in_review', 'scheduled', 'closed')),
    priority TEXT NOT NULL DEFAULT 'moderate'
        CHECK (priority IN ('low', 'moderate', 'high')),
    pathway TEXT,
    owner_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    summary TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS case_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    author TEXT NOT NULL,
    body TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action TEXT NOT NULL,
    entity TEXT NOT NULL,
    entity_id TEXT,
    detail TEXT,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_cases_person ON cases(person_id);
CREATE INDEX IF NOT EXISTS idx_cases_owner ON cases(owner_id);
CREATE INDEX IF NOT EXISTS idx_notes_case ON case_notes(case_id);
"""


def db_path() -> Path:
    return Path(config.DB_PATH)


def _now() -> str:
    return utc_now_iso()


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()

def _row(row: sqlite3.Row | None) -> dict | None:
    return dict(row) if row is not None else None


def _audit(connection: sqlite3.Connection, action: str, entity: str, entity_id: object, detail: str = "") -> None:
    connection.execute(
        "INSERT INTO audit_log(action, entity, entity_id, detail, created_at) VALUES (?, ?, ?, ?, ?)",
        (action, entity, str(entity_id), detail, _now()),
    )


def init_db() -> Path:
    with connect() as connection:
        connection.executescript(SCHEMA)
    return db_path()


# --------------------------------------------------------------------------- #
# Users
# --------------------------------------------------------------------------- #
def list_users() -> list[dict]:
    with connect() as connection:
        rows = connection.execute("SELECT * FROM users ORDER BY role, name").fetchall()
    return [dict(row) for row in rows]


def get_user(user_id: int) -> dict | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return _row(row)


def get_user_by_email(email: str) -> dict | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    return _row(row)


def create_user(name: str, email: str, role: str = "viewer") -> dict:
    if role not in USER_ROLES:
        raise ValueError(f"role must be one of {sorted(USER_ROLES)}")
    with connect() as connection:
        cursor = connection.execute(
            "INSERT INTO users(name, email, role, created_at) VALUES (?, ?, ?, ?)",
            (name, email, role, _now()),
        )
        user_id = cursor.lastrowid
        _audit(connection, "create", "user", user_id, email)
    return get_user(int(user_id))  # type: ignore[arg-type]


def delete_user(user_id: int) -> bool:
    with connect() as connection:
        cursor = connection.execute("DELETE FROM users WHERE id = ?", (user_id,))
        _audit(connection, "delete", "user", user_id)
    return cursor.rowcount > 0


# --------------------------------------------------------------------------- #
# Cases
# --------------------------------------------------------------------------- #
def list_cases(status: str | None = None, owner_id: int | None = None) -> list[dict]:
    clauses: list[str] = []
    params: list[object] = []
    if status:
        clauses.append("c.status = ?")
        params.append(status)
    if owner_id is not None:
        clauses.append("c.owner_id = ?")
        params.append(owner_id)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"""
        SELECT c.*, u.name AS owner_name,
               (SELECT COUNT(*) FROM case_notes n WHERE n.case_id = c.id) AS note_count
        FROM cases c
        LEFT JOIN users u ON u.id = c.owner_id
        {where}
        ORDER BY
            CASE c.priority WHEN 'high' THEN 0 WHEN 'moderate' THEN 1 ELSE 2 END,
            c.updated_at DESC
    """
    with connect() as connection:
        rows = connection.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def get_case(case_id: int) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            """SELECT c.*, u.name AS owner_name FROM cases c
               LEFT JOIN users u ON u.id = c.owner_id WHERE c.id = ?""",
            (case_id,),
        ).fetchone()
    return _row(row)


def create_case(
    person_id: str,
    title: str,
    status: str = "open",
    priority: str = "moderate",
    pathway: str | None = None,
    owner_id: int | None = None,
    summary: str | None = None,
) -> dict:
    if status not in CASE_STATUSES:
        raise ValueError(f"invalid status; must be one of {sorted(CASE_STATUSES)}")
    if priority not in CASE_PRIORITIES:
        raise ValueError(f"invalid priority; must be one of {sorted(CASE_PRIORITIES)}")
    now = _now()
    with connect() as connection:
        cursor = connection.execute(
            """INSERT INTO cases(person_id, title, status, priority, pathway, owner_id, summary, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (person_id, title, status, priority, pathway, owner_id, summary, now, now),
        )
        case_id = int(cursor.lastrowid)
        _audit(connection, "create", "case", case_id, person_id)
    return get_case(case_id) or {}


def update_case(case_id: int, **fields) -> dict | None:
    allowed = {"title", "status", "priority", "pathway", "owner_id", "summary", "person_id"}
    updates = {key: value for key, value in fields.items() if key in allowed and value is not None}
    if not updates:
        return get_case(case_id)
    if "status" in updates and updates["status"] not in CASE_STATUSES:
        raise ValueError(f"invalid status; must be one of {sorted(CASE_STATUSES)}")
    if "priority" in updates and updates["priority"] not in CASE_PRIORITIES:
        raise ValueError(f"invalid priority; must be one of {sorted(CASE_PRIORITIES)}")
    updates["updated_at"] = _now()
    assignments = ", ".join(f"{key} = ?" for key in updates)
    values = list(updates.values()) + [case_id]
    with connect() as connection:
        cursor = connection.execute(f"UPDATE cases SET {assignments} WHERE id = ?", values)
        _audit(connection, "update", "case", case_id, ",".join(updates))
    if cursor.rowcount == 0:
        return None
    return get_case(case_id)


def delete_case(case_id: int) -> bool:
    with connect() as connection:
        cursor = connection.execute("DELETE FROM cases WHERE id = ?", (case_id,))
        _audit(connection, "delete", "case", case_id)
    return cursor.rowcount > 0


# --------------------------------------------------------------------------- #
# Notes
# --------------------------------------------------------------------------- #
def list_notes(case_id: int) -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM case_notes WHERE case_id = ? ORDER BY created_at DESC",
            (case_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def add_note(case_id: int, author: str, body: str) -> dict:
    if not body.strip():
        raise ValueError("note body must not be empty")
    with connect() as connection:
        exists = connection.execute("SELECT 1 FROM cases WHERE id = ?", (case_id,)).fetchone()
        if exists is None:
            raise LookupError(f"case {case_id} not found")
        cursor = connection.execute(
            "INSERT INTO case_notes(case_id, author, body, created_at) VALUES (?, ?, ?, ?)",
            (case_id, author, body.strip(), _now()),
        )
        note_id = int(cursor.lastrowid)
        connection.execute(
            "UPDATE cases SET updated_at = ? WHERE id = ?", (_now(), case_id)
        )
        _audit(connection, "create", "note", note_id, f"case:{case_id}")
        row = connection.execute("SELECT * FROM case_notes WHERE id = ?", (note_id,)).fetchone()
    return dict(row)  # type: ignore[arg-type]


def stats() -> dict:
    with connect() as connection:
        cases = connection.execute("SELECT COUNT(*) AS n FROM cases").fetchone()["n"]
        users = connection.execute("SELECT COUNT(*) AS n FROM users").fetchone()["n"]
        notes = connection.execute("SELECT COUNT(*) AS n FROM case_notes").fetchone()["n"]
        by_status = {
            row["status"]: row["n"]
            for row in connection.execute(
                "SELECT status, COUNT(*) AS n FROM cases GROUP BY status"
            ).fetchall()
        }
    return {"cases": cases, "users": users, "notes": notes, "cases_by_status": by_status}


def seed_demo() -> dict:
    """Create a small demo dataset if the store is empty (idempotent)."""
    init_db()
    created = {"users": 0, "cases": 0, "notes": 0}
    if not list_users():
        admin = create_user("Programme Admin", "admin@previa.local", "admin")
        practitioner = create_user("Dr. Noor", "noor@previa.local", "practitioner")
        create_user("Reviewer", "reviewer@previa.local", "viewer")
        created["users"] = 3
    else:
        users = list_users()
        admin = next((u for u in users if u["role"] == "admin"), users[0])
        practitioner = next((u for u in users if u["role"] == "practitioner"), users[0])

    if not list_cases():
        demo = [
            ("P000002", "Adult screening follow-up", "in_review", "high", "Adult comprehensive screening + preventive actions", practitioner["id"], "Invited, accepted, follow-up pending."),
            ("P000005", "Child growth review", "open", "moderate", "Well-Child Visit + growth & micronutrient focus", practitioner["id"], "Caregiver prefers WhatsApp; diet diversity review."),
            ("P000011", "Recall after missed visit", "scheduled", "high", "Adult comprehensive screening + preventive actions", admin["id"], "Recall scheduled; confirm attendance."),
            ("P000017", "Diet counselling", "open", "moderate", "Well-Child Visit + growth & micronutrient focus", None, "Low diet diversity; add pulses and leafy vegetables."),
        ]
        for person_id, title, status, priority, pathway, owner_id, summary in demo:
            case = create_case(person_id, title, status, priority, pathway, owner_id, summary)
            created["cases"] += 1
            note = add_note(case["id"], practitioner["name"], "Synthetic demo note. Confirm before outreach.")
            created["notes"] += 1
    return created
