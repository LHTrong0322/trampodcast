"""Thư viện transcript: SQLite lưu cache, lịch sử, hàng đợi batch."""
import json
import sqlite3
import threading
from datetime import datetime, timezone

from .config import DB_FILE

_LOCK = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS videos (
    key TEXT PRIMARY KEY,
    platform TEXT NOT NULL,
    video_id TEXT NOT NULL,
    source_url TEXT,
    title TEXT,
    creator TEXT,
    duration REAL,
    language TEXT,
    method TEXT,
    model TEXT,
    extracted_at TEXT,
    status TEXT NOT NULL,
    error TEXT,
    attempts INTEGER DEFAULT 0,
    out_dir TEXT,
    updated_at TEXT
);
CREATE TABLE IF NOT EXISTS aliases (
    input TEXT PRIMARY KEY,
    key TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS batches (
    id TEXT PRIMARY KEY,
    created_at TEXT,
    source TEXT,
    total INTEGER,
    status TEXT,
    finished_at TEXT
);
CREATE TABLE IF NOT EXISTS batch_items (
    batch_id TEXT,
    position INTEGER,
    input TEXT,
    key TEXT,
    status TEXT,
    error TEXT,
    seconds REAL,
    method TEXT,
    PRIMARY KEY (batch_id, position)
);
"""


def now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


class Library:
    def __init__(self, path=DB_FILE):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.executescript(SCHEMA)
        cols = [r[1] for r in self.conn.execute("PRAGMA table_info(batches)")]
        if "options" not in cols:
            self.conn.execute("ALTER TABLE batches ADD COLUMN options TEXT")
            self.conn.commit()

    def _exec(self, sql, args=()):
        with _LOCK:
            cur = self.conn.execute(sql, args)
            self.conn.commit()
            return cur

    def _one(self, sql, args=()):
        with _LOCK:
            row = self.conn.execute(sql, args).fetchone()
        return dict(row) if row else None

    def _all(self, sql, args=()):
        with _LOCK:
            return [dict(r) for r in self.conn.execute(sql, args).fetchall()]

    # video
    def get(self, key):
        return self._one("SELECT * FROM videos WHERE key=?", (key,))

    def key_for_input(self, inp):
        row = self._one("SELECT key FROM aliases WHERE input=?", (inp,))
        return row["key"] if row else None

    def remember_input(self, inp, key):
        self._exec("INSERT OR REPLACE INTO aliases(input, key) VALUES (?, ?)", (inp, key))

    def upsert(self, key, **fields):
        fields["updated_at"] = now()
        cur = self.get(key)
        if cur is None:
            fields.setdefault("status", "pending")
            cols = ["key"] + list(fields)
            self._exec(
                f"INSERT INTO videos({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                [key] + list(fields.values()),
            )
        else:
            sets = ",".join(f"{k}=?" for k in fields)
            self._exec(f"UPDATE videos SET {sets} WHERE key=?", list(fields.values()) + [key])

    def bump_attempts(self, key):
        self._exec("UPDATE videos SET attempts=COALESCE(attempts,0)+1 WHERE key=?", (key,))

    def list(self, status=None, platform=None, limit=50):
        sql, args = "SELECT * FROM videos WHERE 1=1", []
        if status:
            sql += " AND status=?"
            args.append(status)
        if platform:
            sql += " AND platform=?"
            args.append(platform)
        sql += " ORDER BY updated_at DESC LIMIT ?"
        args.append(limit)
        return self._all(sql, args)

    def stats(self):
        return self._all("SELECT platform, status, COUNT(*) AS n FROM videos GROUP BY platform, status ORDER BY platform")

    # batch
    def create_batch(self, batch_id, source, inputs, options=None):
        self._exec(
            "INSERT INTO batches(id, created_at, source, total, status, options) VALUES (?,?,?,?,?,?)",
            (batch_id, now(), source, len(inputs), "running", json.dumps(options or {}, ensure_ascii=False)),
        )
        with _LOCK:
            self.conn.executemany(
                "INSERT INTO batch_items(batch_id, position, input, status) VALUES (?,?,?,?)",
                [(batch_id, i, inp, "pending") for i, inp in enumerate(inputs)],
            )
            self.conn.commit()

    def batch(self, batch_id):
        return self._one("SELECT * FROM batches WHERE id=?", (batch_id,))

    def last_unfinished_batch(self):
        return self._one("SELECT * FROM batches WHERE status!='done' ORDER BY created_at DESC LIMIT 1")

    def batch_items(self, batch_id):
        return self._all("SELECT * FROM batch_items WHERE batch_id=? ORDER BY position", (batch_id,))

    def set_item(self, batch_id, position, **fields):
        sets = ",".join(f"{k}=?" for k in fields)
        self._exec(
            f"UPDATE batch_items SET {sets} WHERE batch_id=? AND position=?",
            list(fields.values()) + [batch_id, position],
        )

    def reset_unfinished(self, batch_id):
        self._exec("UPDATE batch_items SET status='pending' WHERE batch_id=? AND status='running'", (batch_id,))

    def finish_batch(self, batch_id):
        self._exec("UPDATE batches SET status='done', finished_at=? WHERE id=?", (now(), batch_id))


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2)
