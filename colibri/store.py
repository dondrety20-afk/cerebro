"""Local persistence. SQLite is a prototype store, not a distributed Cerebro ledger."""
import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path: str):
        self.path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _init_db(self):
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS identity (
              id TEXT PRIMARY KEY, display_name TEXT NOT NULL,
              human_binding TEXT NOT NULL, lifecycle TEXT NOT NULL,
              created_at TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS memories (
              id TEXT PRIMARY KEY, content TEXT NOT NULL, tags TEXT NOT NULL,
              created_at TEXT NOT NULL, archived INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS events (
              seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE NOT NULL,
              kind TEXT NOT NULL, payload TEXT NOT NULL, previous_hash TEXT,
              event_hash TEXT NOT NULL, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS proposals (
              id TEXT PRIMARY KEY, description TEXT NOT NULL, action_type TEXT NOT NULL,
              payload TEXT NOT NULL, status TEXT NOT NULL, approval_token TEXT,
              created_at TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS resource_entries (
              id TEXT PRIMARY KEY, direction TEXT NOT NULL, units REAL NOT NULL,
              reason TEXT NOT NULL, created_at TEXT NOT NULL
            );
            """)
        self.ensure_identity()

    def ensure_identity(self):
        with self.connect() as db:
            row = db.execute("SELECT id FROM identity LIMIT 1").fetchone()
            if not row:
                stamp = now()
                db.execute(
                    "INSERT INTO identity VALUES (?, ?, ?, ?, ?, ?)",
                    (str(uuid.uuid4()), "Colibrì", "unbound-development-instance",
                     "dormant", stamp, stamp),
                )
                self.append_event(db, "identity.initialized", {"lifecycle": "dormant"})

    @staticmethod
    def _hash_event(kind: str, payload: dict[str, Any], previous_hash: str | None, stamp: str) -> str:
        import hashlib
        body = json.dumps(
            {"kind": kind, "payload": payload, "previous_hash": previous_hash, "created_at": stamp},
            sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        )
        return hashlib.sha256(body.encode()).hexdigest()

    def append_event(self, db, kind: str, payload: dict[str, Any]):
        previous = db.execute("SELECT event_hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
        prev_hash = previous["event_hash"] if previous else None
        stamp = now()
        digest = self._hash_event(kind, payload, prev_hash, stamp)
        db.execute(
            "INSERT INTO events (id,kind,payload,previous_hash,event_hash,created_at) VALUES (?,?,?,?,?,?)",
            (str(uuid.uuid4()), kind, json.dumps(payload, ensure_ascii=False), prev_hash, digest, stamp),
        )

    def identity(self) -> dict:
        with self.connect() as db:
            row = db.execute("SELECT * FROM identity LIMIT 1").fetchone()
            return dict(row)

    def set_lifecycle(self, state: str):
        allowed = {"active", "dormant", "ended"}
        if state not in allowed:
            raise ValueError(f"Lifecycle must be one of {sorted(allowed)}")
        with self.connect() as db:
            current = db.execute("SELECT lifecycle FROM identity LIMIT 1").fetchone()["lifecycle"]
            if current == "ended" and state != "ended":
                raise ValueError("An ended instance cannot be reactivated in this prototype")
            stamp = now()
            db.execute("UPDATE identity SET lifecycle=?, updated_at=?", (state, stamp))
            self.append_event(db, "identity.lifecycle_changed", {"from": current, "to": state})

    def add_memory(self, content: str, tags: list[str] | None = None) -> str:
        memory_id = str(uuid.uuid4())
        stamp = now()
        with self.connect() as db:
            db.execute(
                "INSERT INTO memories (id,content,tags,created_at) VALUES (?,?,?,?)",
                (memory_id, content, json.dumps(tags or []), stamp),
            )
            self.append_event(db, "memory.added", {"memory_id": memory_id, "tags": tags or []})
        return memory_id

    def memories(self, ids: list[str] | None = None) -> list[dict]:
        with self.connect() as db:
            if ids is None:
                rows = db.execute("SELECT * FROM memories WHERE archived=0 ORDER BY created_at").fetchall()
            elif not ids:
                return []
            else:
                marks = ",".join("?" for _ in ids)
                rows = db.execute(
                    f"SELECT * FROM memories WHERE archived=0 AND id IN ({marks})", ids
                ).fetchall()
            return [{**dict(r), "tags": json.loads(r["tags"])} for r in rows]

    def propose(self, description: str, action_type: str, payload: dict) -> str:
        proposal_id, stamp = str(uuid.uuid4()), now()
        with self.connect() as db:
            db.execute(
                "INSERT INTO proposals VALUES (?,?,?,?,?,?,?,?)",
                (proposal_id, description, action_type, json.dumps(payload), "pending", None, stamp, stamp),
            )
            self.append_event(db, "action.proposed", {"proposal_id": proposal_id, "action_type": action_type})
        return proposal_id

    def approve(self, proposal_id: str) -> str:
        token = str(uuid.uuid4())
        with self.connect() as db:
            row = db.execute("SELECT status FROM proposals WHERE id=?", (proposal_id,)).fetchone()
            if not row:
                raise KeyError("Proposal not found")
            if row["status"] != "pending":
                raise ValueError("Only pending proposals can be approved")
            stamp = now()
            db.execute(
                "UPDATE proposals SET status='approved', approval_token=?, updated_at=? WHERE id=?",
                (token, stamp, proposal_id),
            )
            self.append_event(db, "action.approved", {"proposal_id": proposal_id})
        return token

    def consume_approval(self, proposal_id: str, token: str) -> dict:
        with self.connect() as db:
            row = db.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
            if not row:
                raise KeyError("Proposal not found")
            if row["status"] != "approved" or not row["approval_token"] or row["approval_token"] != token:
                raise PermissionError("Valid, unused approval required")
            stamp = now()
            db.execute(
                "UPDATE proposals SET status='executed', approval_token=NULL, updated_at=? WHERE id=?",
                (stamp, proposal_id),
            )
            self.append_event(db, "action.executed", {"proposal_id": proposal_id})
            return {**dict(row), "payload": json.loads(row["payload"])}

    def add_resource_entry(self, direction: str, units: float, reason: str) -> str:
        if direction not in {"credit", "debit"} or units <= 0:
            raise ValueError("direction must be credit/debit and units must be positive")
        entry_id, stamp = str(uuid.uuid4()), now()
        with self.connect() as db:
            db.execute("INSERT INTO resource_entries VALUES (?,?,?,?,?)",
                       (entry_id, direction, units, reason, stamp))
            self.append_event(db, "resources.recorded", {
                "entry_id": entry_id, "direction": direction, "units": units, "reason": reason
            })
        return entry_id

    def resource_balance(self) -> float:
        with self.connect() as db:
            row = db.execute("""
              SELECT COALESCE(SUM(CASE direction WHEN 'credit' THEN units ELSE -units END),0) AS balance
              FROM resource_entries
            """).fetchone()
            return float(row["balance"])

    def export(self) -> dict:
        with self.connect() as db:
            result = {}
            for table in ("identity", "memories", "events", "proposals", "resource_entries"):
                result[table] = [dict(r) for r in db.execute(f"SELECT * FROM {table}").fetchall()]
            return result
