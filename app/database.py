"""SQLite persistence for analysis history."""
from pathlib import Path
import sqlite3
import json
from datetime import datetime
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "loglens.db"
def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                analyzed_at TEXT NOT NULL,
                total_lines INTEGER NOT NULL,
                error_count INTEGER NOT NULL,
                critical_count INTEGER NOT NULL,
                warning_count INTEGER NOT NULL,
                unparsed_count INTEGER NOT NULL,
                level_counts TEXT NOT NULL
            )
        """)
def save_analysis(filename: str, summary: dict, level_counts: dict) -> int:
    initialize_database()
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO analyses
            (filename, analyzed_at, total_lines, error_count, critical_count,
             warning_count, unparsed_count, level_counts)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (filename, datetime.now().isoformat(timespec="seconds"),
              summary["total"], summary["errors"], summary["critical"],
              summary["warnings"], summary["unparsed"], json.dumps(level_counts)))
        return int(cursor.lastrowid)
def get_history(limit: int = 100):
    initialize_database()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM analyses ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in rows]
