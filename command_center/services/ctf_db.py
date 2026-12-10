from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from command_center.core.ctf import CTF_CATEGORIES, Challenge, Competition


SCHEMA = """
CREATE TABLE IF NOT EXISTS competitions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    event TEXT DEFAULT '',
    location TEXT DEFAULT 'local',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS challenges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    competition TEXT NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    difficulty TEXT DEFAULT 'unknown',
    description TEXT DEFAULT '',
    status TEXT DEFAULT 'open',
    workspace_path TEXT DEFAULT '',
    tags TEXT DEFAULT '',
    flag_redacted INTEGER DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(competition, name, category)
);
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    challenge_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY(challenge_id) REFERENCES challenges(id)
);
"""


class CTFStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        self._ensure_columns()
        self.conn.commit()

    def _ensure_columns(self) -> None:
        cols = {r[1] for r in self.conn.execute("PRAGMA table_info(challenges)").fetchall()}
        if "updated_at" not in cols:
            self.conn.execute("ALTER TABLE challenges ADD COLUMN updated_at TEXT DEFAULT ''")

    def close(self) -> None:
        self.conn.close()

    def add_competition(self, comp: Competition) -> None:
        self.conn.execute(
            "INSERT OR IGNORE INTO competitions(name,event,location,created_at) VALUES (?,?,?,?)",
            (comp.name, comp.event, comp.location, comp.created_at),
        )
        self.conn.commit()

    def list_competitions(self) -> list[dict[str, Any]]:
        rows = self.conn.execute("SELECT * FROM competitions ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]

    def add_challenge(self, ch: Challenge, created_at: str | None = None) -> int:
        ch.validate()
        ts = created_at or datetime.now(timezone.utc).isoformat()
        self.conn.execute(
            """INSERT INTO challenges
            (competition,name,category,difficulty,description,status,workspace_path,tags,flag_redacted,created_at,updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(competition,name,category) DO UPDATE SET
              difficulty=excluded.difficulty,
              description=excluded.description,
              status=excluded.status,
              workspace_path=excluded.workspace_path,
              tags=excluded.tags,
              flag_redacted=excluded.flag_redacted,
              updated_at=excluded.updated_at
            """,
            (ch.competition, ch.name, ch.category, ch.difficulty, ch.description, ch.status.value,
             ch.workspace_path, ",".join(ch.tags), 1 if ch.flag_redacted else 0, ts, ts),
        )
        self.conn.commit()
        row = self.conn.execute(
            "SELECT id FROM challenges WHERE competition=? AND name=? AND category=?",
            (ch.competition, ch.name, ch.category),
        ).fetchone()
        if row is None:
            raise RuntimeError("Failed to persist challenge")
        return int(row["id"])

    def get_challenge(self, challenge_id: int) -> dict[str, Any] | None:
        row = self.conn.execute("SELECT * FROM challenges WHERE id=?", (challenge_id,)).fetchone()
        return dict(row) if row else None

    def list_challenges(self, competition: str | None = None, category: str | None = None, status: str | None = None) -> list[dict[str, Any]]:
        q = "SELECT * FROM challenges WHERE 1=1"
        params: list[Any] = []
        if competition:
            q += " AND competition=?"
            params.append(competition)
        if category:
            q += " AND category=?"
            params.append(category)
        if status:
            q += " AND status=?"
            params.append(status)
        q += " ORDER BY competition, category, name"
        rows = self.conn.execute(q, params).fetchall()
        return [dict(r) for r in rows]

    def update_status(self, challenge_id: int, status: str) -> None:
        self.conn.execute(
            "UPDATE challenges SET status=?, updated_at=? WHERE id=?",
            (status, datetime.now(timezone.utc).isoformat(), challenge_id),
        )
        self.conn.commit()

    def add_note(self, challenge_id: int, content: str) -> int:
        cur = self.conn.execute(
            "INSERT INTO notes(challenge_id, content, created_at) VALUES (?,?,?)",
            (challenge_id, content, datetime.now(timezone.utc).isoformat()),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def list_notes(self, challenge_id: int) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT * FROM notes WHERE challenge_id=? ORDER BY created_at DESC",
            (challenge_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    def stats(self) -> dict[str, Any]:
        total = self.conn.execute("SELECT COUNT(*) FROM challenges").fetchone()[0]
        by_status = {r[0]: r[1] for r in self.conn.execute("SELECT status, COUNT(*) FROM challenges GROUP BY status").fetchall()}
        by_cat = {r[0]: r[1] for r in self.conn.execute("SELECT category, COUNT(*) FROM challenges GROUP BY category").fetchall()}
        comps = self.conn.execute("SELECT COUNT(*) FROM competitions").fetchone()[0]
        solved = by_status.get("solved", 0)
        pct = round((solved / total * 100), 1) if total else 0.0
        return {"competitions": comps, "challenges": total, "solved": solved, "solved_pct": pct, "by_status": by_status, "by_category": by_cat}
