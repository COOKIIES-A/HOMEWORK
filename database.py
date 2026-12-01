import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Optional

import config


@contextmanager
def connect():
    con = sqlite3.connect(config.DATABASE_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()


def init_db():
    with connect() as con:
        con.executescript(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                image_paths TEXT,
                created_at TEXT NOT NULL
            );
            """
        )


def create_conversation(title: str = "New conversation") -> int:
    now = datetime.utcnow().isoformat()
    with connect() as con:
        cur = con.execute(
            "INSERT INTO conversations(title, created_at, updated_at) VALUES (?, ?, ?)",
            (title, now, now),
        )
        return cur.lastrowid


def list_conversations(search: Optional[str] = None):
    with connect() as con:
        if search:
            rows = con.execute(
                "SELECT * FROM conversations WHERE title LIKE ? ORDER BY updated_at DESC",
                (f"%{search}%",),
            ).fetchall()
        else:
            rows = con.execute(
                "SELECT * FROM conversations ORDER BY updated_at DESC"
            ).fetchall()
        return [dict(row) for row in rows]


def get_conversation(conversation_id: int):
    with connect() as con:
        row = con.execute(
            "SELECT * FROM conversations WHERE id = ?", (conversation_id,)
        ).fetchone()
        return dict(row) if row else None


def rename_conversation(conversation_id: int, title: str):
    now = datetime.utcnow().isoformat()
    with connect() as con:
        con.execute(
            "UPDATE conversations SET title=?, updated_at=? WHERE id=?",
            (title.strip() or "Untitled conversation", now, conversation_id),
        )


def delete_conversation(conversation_id: int):
    with connect() as con:
        con.execute("DELETE FROM messages WHERE conversation_id=?", (conversation_id,))
        con.execute("DELETE FROM conversations WHERE id=?", (conversation_id,))


def clear_conversation(conversation_id: int):
    with connect() as con:
        con.execute("DELETE FROM messages WHERE conversation_id=?", (conversation_id,))


def add_message(conversation_id: int, role: str, content: str):
    now = datetime.utcnow().isoformat()
    with connect() as con:
        con.execute(
            "INSERT INTO messages(conversation_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (conversation_id, role, content, now),
        )
        con.execute(
            "UPDATE conversations SET updated_at=? WHERE id=?", (now, conversation_id)
        )


def get_messages(conversation_id: int):
    with connect() as con:
        rows = con.execute(
            "SELECT role, content FROM messages WHERE conversation_id=? ORDER BY id",
            (conversation_id,),
        ).fetchall()
        return [dict(row) for row in rows]


def save_assignment(title: str, question: str, answer: str, image_paths=None):
    now = datetime.utcnow().isoformat()
    with connect() as con:
        con.execute(
            "INSERT INTO assignments(title, question, answer, image_paths, created_at) VALUES (?, ?, ?, ?, ?)",
            (title, question, answer, ",".join(image_paths or []), now),
        )
