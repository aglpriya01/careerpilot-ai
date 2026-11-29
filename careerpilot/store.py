"""Minimal persistence: one JSON document per student profile in SQLite."""
import json
import os
import sqlite3
import threading
import uuid

DB_PATH = os.environ.get("CAREERPILOT_DB", os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "careerpilot.db"))
_lock = threading.Lock()


def _conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS profiles (id TEXT PRIMARY KEY, data TEXT NOT NULL, "
                 "updated_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    return conn


def new_id():
    return uuid.uuid4().hex[:12]


def load(pid):
    with _lock, _conn() as conn:
        row = conn.execute("SELECT data FROM profiles WHERE id = ?", (pid,)).fetchone()
    return json.loads(row[0]) if row else None


def save(profile):
    with _lock, _conn() as conn:
        conn.execute("INSERT INTO profiles (id, data) VALUES (?, ?) ON CONFLICT(id) DO UPDATE SET "
                     "data = excluded.data, updated_at = CURRENT_TIMESTAMP", (profile["id"], json.dumps(profile)))
    return profile
