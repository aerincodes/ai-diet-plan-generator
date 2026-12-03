"""Small SQLite store for generated plans.

Plans are too large for a cookie session, so each browser gets a random
owner token in its (signed) session, and plans are saved server-side under
that token. Users only ever see their own plans.
"""
import json
import os
import sqlite3
from datetime import datetime

_SCHEMA = """
CREATE TABLE IF NOT EXISTS plans (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    owner      TEXT    NOT NULL,
    created_at TEXT    NOT NULL,
    source     TEXT    NOT NULL,
    user_json  TEXT    NOT NULL,
    targets_json TEXT  NOT NULL,
    plan_json  TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_plans_owner ON plans (owner, id);
"""


class PlanStore:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with self._connect() as conn:
            conn.executescript(_SCHEMA)

    def _connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def save(self, owner, user, targets, plan, source, keep=5) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO plans (owner, created_at, source, user_json, targets_json, plan_json) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (owner, datetime.now().strftime("%d %b %Y, %I:%M %p"), source,
                 json.dumps(user), json.dumps(targets), json.dumps(plan)),
            )
            # Keep only the most recent `keep` plans for this owner.
            conn.execute(
                "DELETE FROM plans WHERE owner = ? AND id NOT IN "
                "(SELECT id FROM plans WHERE owner = ? ORDER BY id DESC LIMIT ?)",
                (owner, owner, keep),
            )
            return cur.lastrowid

    def get(self, owner, plan_id):
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM plans WHERE owner = ? AND id = ?", (owner, plan_id)
            ).fetchone()
        return self._row(row) if row else None

    def list(self, owner):
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM plans WHERE owner = ? ORDER BY id DESC", (owner,)
            ).fetchall()
        return [self._row(r) for r in rows]

    @staticmethod
    def _row(row):
        return {
            "id": row["id"],
            "created_at": row["created_at"],
            "source": row["source"],
            "user": json.loads(row["user_json"]),
            "targets": json.loads(row["targets_json"]),
            "plan": json.loads(row["plan_json"]),
        }
