from __future__ import annotations

import hashlib
import os
import sqlite3
from pathlib import Path
from typing import Optional

DB_FILE = Path(__file__).with_name("hospital_manager.db")
VALID_ROLES = ("admin", "doctor", "nurse", "patient")
DEFAULT_ADMIN = {
    "username": "admin",
    "password": "admin123",
    "role": "admin",
}


def connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    with connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE COLLATE NOCASE NOT NULL,
                salt BLOB NOT NULL,
                pw_hash BLOB NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin', 'doctor', 'nurse', 'patient'))
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                appt_datetime TEXT NOT NULL,
                doctor_name TEXT NOT NULL,
                patient_name TEXT NOT NULL,
                doctor_user_id INTEGER NOT NULL,
                patient_user_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Scheduled',
                FOREIGN KEY (doctor_user_id) REFERENCES users(id),
                FOREIGN KEY (patient_user_id) REFERENCES users(id)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                actor_user_id INTEGER,
                actor_username TEXT NOT NULL,
                actor_role TEXT NOT NULL,
                action_type TEXT NOT NULL,
                entity_type TEXT NOT NULL,
                entity_id INTEGER,
                details TEXT NOT NULL,
                FOREIGN KEY (actor_user_id) REFERENCES users(id)
            )
            """
        )
        conn.commit()

    if not any_admin_exists():
        create_user(**DEFAULT_ADMIN)


def any_admin_exists() -> bool:
    with connection() as conn:
        row = conn.execute("SELECT 1 FROM users WHERE role = 'admin' LIMIT 1").fetchone()
    return row is not None


def hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.sha256(salt + password.encode("utf-8")).digest()


def log_audit_event(
    action_type: str,
    entity_type: str,
    details: str,
    *,
    entity_id: int | None = None,
    actor_user: dict | None = None,
) -> None:
    if actor_user:
        actor_user_id = actor_user.get("id")
        actor_username = actor_user.get("username", "Unknown")
        actor_role = actor_user.get("role", "unknown")
    else:
        actor_user_id = None
        actor_username = "System"
        actor_role = "system"

    with connection() as conn:
        conn.execute(
            """
            INSERT INTO audit_log (
                actor_user_id,
                actor_username,
                actor_role,
                action_type,
                entity_type,
                entity_id,
                details
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                actor_user_id,
                actor_username,
                actor_role,
                action_type,
                entity_type,
                entity_id,
                details,
            ),
        )
        conn.commit()


def get_audit_logs() -> list[tuple]:
    with connection() as conn:
        return conn.execute(
            """
            SELECT
                id,
                event_time,
                actor_username,
                actor_role,
                action_type,
                entity_type,
                entity_id,
                details
            FROM audit_log
            ORDER BY id DESC
            """
        ).fetchall()


def create_user(username: str, password: str, role: str, actor_user: dict | None = None) -> None:
    if role not in VALID_ROLES:
        raise ValueError(f"Invalid role: {role}")

    salt = os.urandom(16)
    password_hash = hash_password(password, salt)

    with connection() as conn:
        cursor = conn.execute(
            "INSERT INTO users (username, salt, pw_hash, role) VALUES (?, ?, ?, ?)",
            (username, salt, password_hash, role),
        )
        new_user_id = cursor.lastrowid
        conn.commit()

    log_audit_event(
        "CREATE",
        "USER",
        f"Created user '{username}' with role '{role}'",
        entity_id=new_user_id,
        actor_user=actor_user,
    )


def verify_login(username: str, password: str) -> Optional[dict]:
    with connection() as conn:
        row = conn.execute(
            "SELECT id, salt, pw_hash, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()

    if row is None:
        return None

    user_id, salt, password_hash, role = row
    if hash_password(password, salt) != password_hash:
        return None

    return {"id": user_id, "username": username, "role": role}