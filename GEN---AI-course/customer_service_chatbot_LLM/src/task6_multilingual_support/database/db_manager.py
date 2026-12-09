"""SQLite persistence for sessions and conversation messages."""
import sqlite3
from pathlib import Path
from threading import RLock
from datetime import datetime, timezone

class DatabaseManager:
    def __init__(self, db_path="task6_sessions.sqlite3"):
        self.db_path = str(db_path)
        self._lock = RLock()
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.db_path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._lock, self._connect() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL,
                created_at TEXT NOT NULL, last_activity TEXT NOT NULL,
                ended_at TEXT, summary TEXT NOT NULL DEFAULT '')""")
            conn.execute("""CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT NOT NULL,
                role TEXT NOT NULL, content TEXT NOT NULL, language TEXT,
                timestamp TEXT NOT NULL,
                FOREIGN KEY(session_id) REFERENCES sessions(session_id))""")

    def save_session(self, session):
        with self._lock, self._connect() as conn:
            conn.execute("""INSERT INTO sessions
                (session_id, customer_id, created_at, last_activity, ended_at, summary)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                last_activity=excluded.last_activity, ended_at=excluded.ended_at,
                summary=excluded.summary""",
                (session["session_id"], session["customer_id"], session["created_at"],
                 session["last_activity"], session.get("ended_at"), session.get("summary", "")))

    def get_session(self, session_id):
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sessions WHERE session_id=?", (session_id,)).fetchone()
            return dict(row) if row else None

    def latest_customer_session(self, customer_id):
        with self._connect() as conn:
            row = conn.execute("""SELECT * FROM sessions WHERE customer_id=?
                ORDER BY last_activity DESC LIMIT 1""", (str(customer_id),)).fetchone()
            return dict(row) if row else None

    def add_message(self, session_id, role, content, language=None, timestamp=None):
        timestamp = timestamp or datetime.now(timezone.utc).isoformat()
        with self._lock, self._connect() as conn:
            conn.execute("""INSERT INTO messages
                (session_id, role, content, language, timestamp)
                VALUES (?, ?, ?, ?, ?)""",
                (session_id, role, content, language, timestamp))

    def get_messages(self, session_id, limit=10):
        with self._connect() as conn:
            rows = conn.execute("""SELECT role, content, language, timestamp
                FROM messages WHERE session_id=? ORDER BY id DESC LIMIT ?""",
                (session_id, int(limit))).fetchall()
            return [dict(row) for row in reversed(rows)]