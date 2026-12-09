
import sqlite3


def create_database():

    conn = sqlite3.connect("pymentor.db")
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
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            topic TEXT,
            is_correct INTEGER
        )
    """)

    conn.commit()
    conn.close()


def save_result(name, topic, score, total, percentage):

    conn = sqlite3.connect("pymentor.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students
        (name, topic, score, total, percentage)
        VALUES (?, ?, ?, ?, ?)
    """, (name, topic, score, total, percentage))

    conn.commit()
    conn.close()


def save_attempt(name, topic, is_correct):

    conn = sqlite3.connect("pymentor.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO attempts
        (student_name, topic, is_correct)
        VALUES (?, ?, ?)
    """, (name, topic, int(is_correct)))

    conn.commit()
    conn.close()


def get_topic_performance(name):

    conn = sqlite3.connect("pymentor.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT topic, SUM(is_correct), COUNT(*)
        FROM attempts
        WHERE student_name = ?
        GROUP BY topic
    """, (name,))

    records = cursor.fetchall()

    conn.close()

    return records
