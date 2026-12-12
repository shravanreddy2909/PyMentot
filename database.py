
import sqlite3
import uuid
import hashlib
import secrets
import hmac
from datetime import datetime


DB_NAME = "pymentor.db"
HASH_ITERATIONS = 310000


def get_connection():
    return sqlite3.connect(DB_NAME)


# ---------- DATABASE SETUP ----------

def create_database():
    conn = get_connection()
    cursor = conn.cursor()

    # Keep the existing legacy results table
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

    # Student login accounts
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT NOT NULL COLLATE NOCASE UNIQUE,
            email TEXT NOT NULL COLLATE NOCASE UNIQUE,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            created_at TEXT
        )
    """)

    # Existing sessions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            student_name TEXT NOT NULL,
            created_at TEXT
        )
    """)

    # Existing attempts table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            topic TEXT,
            is_correct INTEGER,
            session_id TEXT
        )
    """)

    # Safely upgrade older databases
    cursor.execute("PRAGMA table_info(attempts)")
    attempt_columns = [column[1] for column in cursor.fetchall()]

    if "session_id" not in attempt_columns:
        cursor.execute(
            "ALTER TABLE attempts ADD COLUMN session_id TEXT"
        )

    cursor.execute("PRAGMA table_info(sessions)")
    session_columns = [column[1] for column in cursor.fetchall()]

    if "student_id" not in session_columns:
        cursor.execute(
            "ALTER TABLE sessions ADD COLUMN student_id INTEGER"
        )

    conn.commit()
    conn.close()


# ---------- PASSWORD SECURITY ----------

def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        HASH_ITERATIONS
    )

    return password_hash.hex(), salt.hex()


# ---------- ACCOUNT FUNCTIONS ----------

def create_account(full_name, username, email, password):
    full_name = full_name.strip()
    username = username.strip()
    email = email.strip().lower()

    if not full_name or not username or not email:
        raise ValueError("All fields are required.")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    password_hash, password_salt = hash_password(password)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO accounts (
                full_name,
                username,
                email,
                password_hash,
                password_salt,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            full_name,
            username,
            email,
            password_hash,
            password_salt,
            datetime.now().isoformat()
        ))

        student_id = cursor.lastrowid
        conn.commit()

        return student_id

    except sqlite3.IntegrityError:
        conn.rollback()
        raise ValueError("Username or email already exists.")

    finally:
        conn.close()


def authenticate_account(identifier, password):
    identifier = identifier.strip()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            student_id,
            full_name,
            username,
            email,
            password_hash,
            password_salt
        FROM accounts
        WHERE username = ? COLLATE NOCASE
           OR email = ? COLLATE NOCASE
    """, (identifier, identifier))

    account = cursor.fetchone()
    conn.close()

    if account is None:
        return None

    student_id, full_name, username, email, stored_hash, stored_salt = account

    salt = bytes.fromhex(stored_salt)
    entered_hash, _ = hash_password(password, salt)

    if not hmac.compare_digest(entered_hash, stored_hash):
        return None

    return {
        "student_id": student_id,
        "full_name": full_name,
        "username": username,
        "email": email
    }


def get_account(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT student_id, full_name, username, email
        FROM accounts
        WHERE student_id = ?
    """, (student_id,))

    account = cursor.fetchone()
    conn.close()

    if account is None:
        return None

    return {
        "student_id": account[0],
        "full_name": account[1],
        "username": account[2],
        "email": account[3]
    }


# ---------- QUIZ SESSION FUNCTIONS ----------

def create_session(name, student_id=None):
    session_id = str(uuid.uuid4())

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO sessions
        (session_id, student_name, created_at, student_id)
        VALUES (?, ?, ?, ?)
    """, (
        session_id,
        name,
        datetime.now().isoformat(),
        student_id
    ))

    conn.commit()
    conn.close()

    return session_id


def save_attempt(name, topic, is_correct, session_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO attempts
        (student_name, topic, is_correct, session_id)
        VALUES (?, ?, ?, ?)
    """, (name, topic, int(is_correct), session_id))

    conn.commit()
    conn.close()


def save_session_result(name, topic, score, total, percentage):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students
        (name, topic, score, total, percentage)
        VALUES (?, ?, ?, ?, ?)
    """, (name, topic, score, total, percentage))

    conn.commit()
    conn.close()


# ---------- PERSONAL STUDENT ANALYTICS ----------

def get_student_sessions(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            s.session_id,
            s.created_at,
            COUNT(a.id),
            COALESCE(SUM(a.is_correct), 0)
        FROM sessions s
        LEFT JOIN attempts a
            ON s.session_id = a.session_id
        WHERE s.student_id = ?
        GROUP BY s.session_id, s.created_at
        ORDER BY s.created_at ASC
    """, (student_id,))

    records = cursor.fetchall()
    conn.close()

    return records


def get_student_topic_history(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            a.topic,
            a.session_id,
            s.created_at,
            COUNT(*),
            SUM(a.is_correct)
        FROM attempts a
        JOIN sessions s
            ON a.session_id = s.session_id
        WHERE s.student_id = ?
        GROUP BY a.topic, a.session_id, s.created_at
        ORDER BY s.created_at DESC
    """, (student_id,))

    records = cursor.fetchall()
    conn.close()

    return records


# ---------- EXISTING COMPATIBILITY FUNCTIONS ----------

def get_topic_performance(name, session_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT topic, SUM(is_correct), COUNT(*)
        FROM attempts
        WHERE student_name = ?
        AND session_id = ?
        GROUP BY topic
    """, (name, session_id))

    records = cursor.fetchall()
    conn.close()

    return records


def get_student_history(name):
    conn = get_connection()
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
    conn = get_connection()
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
