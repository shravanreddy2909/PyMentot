import os
import uuid
import hashlib
import secrets
import hmac
from datetime import datetime, timezone

import streamlit as st
from supabase import create_client

HASH_ITERATIONS = 310000
_supabase = None


# ---------- SUPABASE CONNECTION ----------

def get_connection():
    """Return the configured Supabase client (kept as a compatibility name)."""
    global _supabase

    if _supabase is None:
        try:
            url = st.secrets["SUPABASE_URL"]
            key = st.secrets["SUPABASE_KEY"]
        except Exception:
            url = os.getenv("SUPABASE_URL")
            key = os.getenv("SUPABASE_KEY")

        if not url or not key:
            raise RuntimeError(
                "Supabase credentials are missing. Add SUPABASE_URL and "
                "SUPABASE_KEY to .streamlit/secrets.toml."
            )

        _supabase = create_client(url, key)

    return _supabase


def create_database():
    """Check the Supabase connection and confirm the accounts table exists."""
    try:
        get_connection().table("accounts").select("student_id").limit(1).execute()
    except Exception as error:
        raise RuntimeError(
            "Could not connect to Supabase or access the public.accounts table. "
            "Check your secrets and Supabase table setup. Details: " + str(error)
        ) from error


# ---------- PASSWORD SECURITY ----------

def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        HASH_ITERATIONS,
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
    payload = {
        "full_name": full_name,
        "username": username,
        "email": email,
        "password_hash": password_hash,
        "password_salt": password_salt,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        response = get_connection().table("accounts").insert(payload).execute()
        if not response.data:
            raise RuntimeError("Supabase did not return the newly created account.")
        return response.data[0]["student_id"]
    except Exception as error:
        message = str(error).lower()
        if "23505" in message or "duplicate key" in message or "unique" in message:
            raise ValueError("Username or email already exists.") from error
        raise


def authenticate_account(identifier, password):
    identifier = identifier.strip()
    if not identifier or not password:
        return None

    client = get_connection()
    fields = "student_id,full_name,username,email,password_hash,password_salt"

    # Check username first, then email. ilike preserves the old SQLite
    # case-insensitive login behaviour for ordinary usernames and emails.
    response = client.table("accounts").select(fields).ilike("username", identifier).limit(1).execute()
    account = response.data[0] if response.data else None

    if account is None:
        response = client.table("accounts").select(fields).ilike("email", identifier).limit(1).execute()
        account = response.data[0] if response.data else None

    if account is None:
        return None

    salt = bytes.fromhex(account["password_salt"])
    entered_hash, _ = hash_password(password, salt)
    if not hmac.compare_digest(entered_hash, account["password_hash"]):
        return None

    return {
        "student_id": account["student_id"],
        "full_name": account["full_name"],
        "username": account["username"],
        "email": account["email"],
    }


def get_account(student_id):
    response = (
        get_connection().table("accounts")
        .select("student_id,full_name,username,email")
        .eq("student_id", student_id)
        .limit(1)
        .execute()
    )
    return response.data[0] if response.data else None


# ---------- QUIZ SESSION FUNCTIONS ----------

def create_session(name, student_id=None):
    session_id = str(uuid.uuid4())
    payload = {
        "session_id": session_id,
        "student_name": name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "student_id": student_id,
    }
    get_connection().table("sessions").insert(payload).execute()
    return session_id


def save_attempt(name, topic, is_correct, session_id):
    payload = {
        "student_name": name,
        "topic": topic,
        "is_correct": int(bool(is_correct)),
        "session_id": str(session_id),
    }
    get_connection().table("attempts").insert(payload).execute()


def save_session_result(name, topic, score, total, percentage):
    payload = {
        "name": name,
        "topic": topic,
        "score": score,
        "total": total,
        "percentage": percentage,
    }
    get_connection().table("students").insert(payload).execute()


# ---------- PERSONAL STUDENT ANALYTICS ----------

def get_student_sessions(student_id):
    """Return (session_id, created_at, total, correct) rows for one account."""
    client = get_connection()
    sessions_response = (
        client.table("sessions")
        .select("session_id,created_at")
        .eq("student_id", student_id)
        .order("created_at", desc=False)
        .execute()
    )
    sessions = sessions_response.data or []
    if not sessions:
        return []

    session_ids = [row["session_id"] for row in sessions]
    attempts_response = (
        client.table("attempts")
        .select("session_id,is_correct")
        .in_("session_id", session_ids)
        .execute()
    )

    totals = {}
    for attempt in attempts_response.data or []:
        sid = attempt["session_id"]
        if sid not in totals:
            totals[sid] = [0, 0]
        totals[sid][0] += 1
        totals[sid][1] += int(attempt.get("is_correct") or 0)

    return [
        (row["session_id"], row.get("created_at"),
         totals.get(row["session_id"], [0, 0])[0],
         totals.get(row["session_id"], [0, 0])[1])
        for row in sessions
    ]


def get_student_topic_history(student_id):
    """Return (topic, session_id, created_at, total, correct) rows for one account."""
    client = get_connection()
    sessions_response = (
        client.table("sessions")
        .select("session_id,created_at")
        .eq("student_id", student_id)
        .order("created_at", desc=True)
        .execute()
    )
    sessions = sessions_response.data or []
    if not sessions:
        return []

    session_dates = {row["session_id"]: row.get("created_at") for row in sessions}
    session_ids = list(session_dates)
    attempts_response = (
        client.table("attempts")
        .select("topic,session_id,is_correct")
        .in_("session_id", session_ids)
        .execute()
    )

    grouped = {}
    for attempt in attempts_response.data or []:
        key = (attempt.get("topic"), attempt.get("session_id"))
        if key not in grouped:
            grouped[key] = [0, 0]
        grouped[key][0] += 1
        grouped[key][1] += int(attempt.get("is_correct") or 0)

    rows = [
        (topic, session_id, session_dates.get(session_id), values[0], values[1])
        for (topic, session_id), values in grouped.items()
    ]
    rows.sort(key=lambda row: row[2] or "", reverse=True)
    return rows


# ---------- EXISTING COMPATIBILITY FUNCTIONS ----------

def get_topic_performance(name, session_id):
    response = (
        get_connection().table("attempts")
        .select("topic,is_correct")
        .eq("student_name", name)
        .eq("session_id", str(session_id))
        .execute()
    )
    grouped = {}
    for row in response.data or []:
        topic = row.get("topic")
        if topic not in grouped:
            grouped[topic] = [0, 0]
        grouped[topic][0] += int(row.get("is_correct") or 0)
        grouped[topic][1] += 1
    return [(topic, values[0], values[1]) for topic, values in grouped.items()]


def get_student_history(name):
    client = get_connection()
    sessions_response = (
        client.table("sessions").select("session_id,created_at")
        .eq("student_name", name).execute()
    )
    sessions = sessions_response.data or []
    if not sessions:
        return []
    dates = {row["session_id"]: row.get("created_at") for row in sessions}
    attempts_response = (
        client.table("attempts").select("session_id,is_correct")
        .eq("student_name", name).execute()
    )
    grouped = {}
    for row in attempts_response.data or []:
        sid = row.get("session_id")
        if sid not in grouped:
            grouped[sid] = [0, 0]
        grouped[sid][0] += 1
        grouped[sid][1] += int(row.get("is_correct") or 0)
    result = [
        (sid, dates.get(sid), values[0], values[1])
        for sid, values in grouped.items() if sid in dates
    ]
    result.sort(key=lambda row: row[1] or "", reverse=True)
    return result


def get_topic_history(name):
    client = get_connection()
    sessions_response = (
        client.table("sessions").select("session_id,created_at")
        .eq("student_name", name).execute()
    )
    sessions = sessions_response.data or []
    if not sessions:
        return []
    dates = {row["session_id"]: row.get("created_at") for row in sessions}
    attempts_response = (
        client.table("attempts").select("topic,session_id,is_correct")
        .eq("student_name", name).execute()
    )
    grouped = {}
    for row in attempts_response.data or []:
        key = (row.get("topic"), row.get("session_id"))
        if key not in grouped:
            grouped[key] = [0, 0]
        grouped[key][0] += 1
        grouped[key][1] += int(row.get("is_correct") or 0)
    result = [
        (topic, sid, dates.get(sid), values[1], values[0])
        for (topic, sid), values in grouped.items() if sid in dates
    ]
    result.sort(key=lambda row: row[2] or "", reverse=True)
    return result
