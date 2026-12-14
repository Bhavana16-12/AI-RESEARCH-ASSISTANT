
import sqlite3
import json
from datetime import datetime

DATABASE_NAME = "research.db"


def get_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS research_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                report TEXT NOT NULL,
                sources TEXT,
                created_at TEXT NOT NULL
            )
        """)


def save_research(question, report, sources):
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO research_history
            (question, report, sources, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            question,
            report,
            json.dumps(sources),
            datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        ))

        return cursor.lastrowid


def get_all_research():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, question, created_at
            FROM research_history
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_research_by_id(research_id):
    with get_connection() as conn:
        row = conn.execute("""
            SELECT *
            FROM research_history
            WHERE id = ?
        """, (research_id,)).fetchone()

        if row is None:
            return None

        research = dict(row)
        research["sources"] = json.loads(
            research["sources"] or "[]"
        )

        return research


def clear_research_history():
    with get_connection() as conn:
        conn.execute("DELETE FROM research_history")
