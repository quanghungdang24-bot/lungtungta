import os
import json
import sqlite3
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(BASE_DIR, "runtime")
DB_PATH = os.path.join(DB_DIR, "chovietso.sqlite3")

def connect():
    os.makedirs(DB_DIR, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                files TEXT NOT NULL,
                summary TEXT NOT NULL
            )
        """)

def save_run(files, summary):
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO runs(created_at, files, summary) VALUES (?, ?, ?)",
            (datetime.now(timezone.utc).isoformat(), json.dumps(files, ensure_ascii=False),
             json.dumps(summary, ensure_ascii=False))
        )
        return cursor.lastrowid

def get_recent_runs():
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, created_at, files, summary FROM runs ORDER BY id DESC LIMIT 10"
        ).fetchall()
    return [{
        "id": row["id"], "created_at": row["created_at"],
        "files": json.loads(row["files"]), "summary": json.loads(row["summary"])
    } for row in rows]
