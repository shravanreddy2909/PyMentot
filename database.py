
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
