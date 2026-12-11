
import sqlite3
import uuid
from datetime import datetime


DB_NAME = "pymentor.db"


def create_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            topic TEXT,
            score INTEGER,
            total INTEGER,
            percentage REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            student_name TEXT NOT NULL,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            topic TEXT,
            is_correct INTEGER,
            session_id TEXT
        )
    """)

    # Upgrade an older attempts table safely
    cursor.execute("PRAGMA table_info(attempts)")
    columns = [column[1] for column in cursor.fetchall()]

    if "session_id" not in columns:
        cursor.execute(
            "ALTER TABLE attempts ADD COLUMN session_id TEXT"
        )

    conn.commit()
    conn.close()


def create_session(name):
    session_id = str(uuid.uuid4())

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO sessions
        (session_id, student_name, created_at)
        VALUES (?, ?, ?)
    """, (session_id, name, datetime.now().isoformat()))

    conn.commit()
    conn.close()

    return session_id


def save_attempt(name, topic, is_correct, session_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO attempts
        (student_name, topic, is_correct, session_id)
        VALUES (?, ?, ?, ?)
    """, (name, topic, int(is_correct), session_id))

    conn.commit()
    conn.close()


def save_session_result(name, topic, score, total, percentage):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students
        (name, topic, score, total, percentage)
        VALUES (?, ?, ?, ?, ?)
    """, (name, topic, score, total, percentage))

    conn.commit()
    conn.close()


def get_topic_performance(name, session_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            topic,
            SUM(is_correct),
            COUNT(*)
        FROM attempts
        WHERE student_name = ?
        AND session_id = ?
        GROUP BY topic
    """, (name, session_id))

    records = cursor.fetchall()
    conn.close()

    return records


def get_student_history(name):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            a.session_id,
            s.created_at,
            COUNT(*),
            SUM(a.is_correct)
        FROM attempts a
        JOIN sessions s
        ON a.session_id = s.session_id
        WHERE a.student_name = ?
        GROUP BY a.session_id, s.created_at
        ORDER BY s.created_at DESC
    """, (name,))

    records = cursor.fetchall()
    conn.close()
    return records
def get_topic_history(name):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            a.topic,
            a.session_id,
            s.created_at,
            SUM(a.is_correct),
            COUNT(*)
        FROM attempts a
        JOIN sessions s
        ON a.session_id = s.session_id
        WHERE a.student_name = ?
        GROUP BY a.topic, a.session_id, s.created_at
        ORDER BY s.created_at DESC
    """, (name,))

    records = cursor.fetchall()
    conn.close()

    return records