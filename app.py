import random
import uuid

import pandas as pd
import streamlit as st

from database import (
    create_database,
    create_account,
    authenticate_account,
    create_session,
    save_attempt,
    get_student_sessions,
    get_student_topic_history,
)
from questions import questions
from evaluator import evaluate_answer
from ai_tutor import ask_tutor


# =========================================================
# PAGE CONFIG + VISUAL SYSTEM
# =========================================================

st.set_page_config(
    page_title="PyMentor — Learn Python with clarity",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Instrument+Serif:ital@0;1&display=swap');

    :root {
        --paper: #F5F3EC;
        --paper-deep: #ECEDE4;
        --white: #FFFEFA;
        --ink: #202A24;
        --muted: #778078;
        --green: #234C3B;
        --green-dark: #173729;
        --sage: #DCE5D9;
        --line: #E4E5DC;
        --gold: #B38A55;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        color: var(--ink);
    }

    .stApp {
        background: var(--paper);
        color: var(--ink);
    }

    [data-testid="stHeader"] {
        background: rgba(245,243,236,0.88);
    }

    [data-testid="stToolbar"] { right: 1rem; }

    .main .block-container {
        max-width: 1320px;
        padding: 2.2rem 3rem 3rem;
    }

    h1, h2, h3 {
        color: var(--green-dark) !important;
        letter-spacing: -0.035em !important;
    }

    h1, .display-title {
        font-family: 'Instrument Serif', serif !important;
        font-weight: 400 !important;
        letter-spacing: -0.025em !important;
    }

    h1 { font-size: clamp(2.6rem, 4vw, 4.2rem) !important; }
    h2 { font-size: 1.75rem !important; font-weight: 600 !important; }
    h3 { font-size: 1.18rem !important; font-weight: 600 !important; }

    p, label, .stMarkdown, [data-testid="stCaptionContainer"] {
        color: #4E5B52;
    }

    [data-testid="stSidebar"] {
        background: #E9EDE4;
        border-right: 1px solid #DCE2D8;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.6rem;
    }

    [data-testid="stSidebar"] .stRadio > label {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: .14em;
        text-transform: uppercase;
        color: #879087;
    }

    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: .45rem;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        background: transparent;
        border-radius: 10px;
        padding: .55rem .7rem;
        transition: background .18s ease;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: #DDE5DA;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label p {
        color: #34483B !important;
        font-weight: 600;
    }

    /* Buttons */
    .stButton > button,
    .stFormSubmitButton > button {
        background: var(--green) !important;
        color: #F8F4E9 !important;
        border: 1px solid var(--green) !important;
        border-radius: 8px !important;
        min-height: 2.75rem;
        padding: .55rem 1.15rem !important;
        font-weight: 600 !important;
        box-shadow: none !important;
        transition: all .18s ease !important;
    }

    .stButton > button *,
    .stFormSubmitButton > button * {
        color: #F8F4E9 !important;
        -webkit-text-fill-color: #F8F4E9 !important;
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        background: var(--green-dark) !important;
        border-color: var(--green-dark) !important;
        transform: translateY(-1px);
        box-shadow: 0 5px 14px rgba(23,55,41,.13) !important;
    }

    .stButton > button:focus,
    .stFormSubmitButton > button:focus {
        box-shadow: 0 0 0 3px rgba(179,138,85,.25) !important;
    }

    /* Inputs */
    .stTextInput input, .stTextArea textarea {
        background: var(--white) !important;
        color: var(--ink) !important;
        border: 1px solid #D9DED5 !important;
        border-radius: 8px !important;
    }

    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #78927D !important;
        box-shadow: 0 0 0 1px #78927D !important;
    }

    [data-baseweb="tab-list"] {
        gap: 1.2rem;
        border-bottom: 1px solid var(--line);
    }

    [data-baseweb="tab"] {
        color: #718076;
        font-weight: 600;
    }

    [aria-selected="true"][data-baseweb="tab"] {
        color: var(--green) !important;
    }

    [data-testid="stMetric"] {
        background: var(--white);
        border: 1px solid var(--line);
        border-radius: 12px;
        padding: 1.05rem 1.15rem;
    }

    [data-testid="stMetricLabel"] {
        color: #778078 !important;
        font-size: .78rem;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: var(--green-dark) !important;
        font-weight: 700;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--white);
        border: 1px solid var(--line);
        border-radius: 12px;
    }

    [data-testid="stProgress"] > div > div > div {
        background: var(--green) !important;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--line);
        border-radius: 10px;
        overflow: hidden;
    }

    hr {
        border-color: var(--line) !important;
        margin: 1.6rem 0;
    }

    .eyebrow {
        color: var(--gold);
        font-size: .68rem;
        font-weight: 700;
        letter-spacing: .19em;
        text-transform: uppercase;
        margin-bottom: .5rem;
    }

    .muted-copy {
        color: var(--muted);
        font-size: .94rem;
        line-height: 1.7;
    }

    .brand-wordmark {
        font-family: 'Instrument Serif', serif;
        color: var(--green-dark);
        font-size: 2.05rem;
        line-height: 1;
        letter-spacing: -.03em;
    }

    .hero-panel {
        background: #E7ECE3;
        border: 1px solid #DCE4D9;
        border-radius: 16px;
        padding: 2.2rem 2.4rem;
        margin: .6rem 0 1.6rem;
    }

    .hero-panel .hero-kicker {
        color: #8B704D;
        text-transform: uppercase;
        font-size: .68rem;
        letter-spacing: .18em;
        font-weight: 700;
        margin-bottom: .7rem;
    }

    .hero-panel .hero-heading {
        font-family: 'Instrument Serif', serif;
        color: #1C3B2D;
        font-size: clamp(2.2rem, 4vw, 3.5rem);
        line-height: 1.02;
        letter-spacing: -.025em;
        margin: 0;
    }

    .hero-panel .hero-sub {
        color: #5E6B60;
        max-width: 660px;
        line-height: 1.7;
        margin-top: .9rem;
    }

    .section-kicker {
        color: #9A805D;
        text-transform: uppercase;
        font-size: .68rem;
        font-weight: 700;
        letter-spacing: .16em;
        margin-bottom: .35rem;
    }

    .question-number {
        color: #A18155;
        font-size: .7rem;
        font-weight: 700;
        letter-spacing: .16em;
        text-transform: uppercase;
    }

    .auth-shell {
        max-width: 900px;
        margin: 2rem auto;
        background: #FFFEFA;
        border: 1px solid #E4E5DC;
        border-radius: 18px;
        padding: 2rem 2.2rem;
    }

    .chat-answer {
        background: #FFFEFA;
        border: 1px solid #E4E5DC;
        border-left: 3px solid #78927D;
        border-radius: 4px 12px 12px 4px;
        padding: 1.2rem 1.35rem;
        line-height: 1.8;
    }

    .footer-note {
        color: #929A91;
        font-size: .72rem;
        letter-spacing: .08em;
        text-align: center;
        padding: 1.4rem 0 .3rem;
    }

    @media (max-width: 800px) {
        .main .block-container { padding: 1.2rem 1rem 2rem; }
        .hero-panel { padding: 1.5rem; }
        .auth-shell { padding: 1.2rem; margin: .5rem auto; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

create_database()


# =========================================================
# DATA HELPERS
# =========================================================

def _history_records_to_dataframe(records, columns):
    normalized = []
    for record in records or []:
        if isinstance(record, dict):
            if columns == ["session_id", "created_at", "total", "correct"]:
                normalized.append({
                    "session_id": record.get("session_id"),
                    "created_at": record.get("created_at"),
                    "total": record.get("total", record.get("question_count", record.get("count", 0))),
                    "correct": record.get("correct", record.get("correct_count", record.get("sum", 0))),
                })
            else:
                normalized.append({
                    "topic": record.get("topic"),
                    "session_id": record.get("session_id"),
                    "created_at": record.get("created_at"),
                    "total": record.get("total", record.get("question_count", record.get("count", 0))),
                    "correct": record.get("correct", record.get("correct_count", record.get("sum", 0))),
                })
        else:
            normalized.append(dict(zip(columns, record)))

    frame = pd.DataFrame(normalized, columns=columns)
    if not frame.empty:
        frame["total"] = pd.to_numeric(frame["total"], errors="coerce").fillna(0)
        frame["correct"] = pd.to_numeric(frame["correct"], errors="coerce").fillna(0)
    return frame


def get_session_history(student_id):
    return _history_records_to_dataframe(
        get_student_sessions(student_id),
        ["session_id", "created_at", "total", "correct"],
    )


def get_topic_history(student_id):
    return _history_records_to_dataframe(
        get_student_topic_history(student_id),
        ["topic", "session_id", "created_at", "total", "correct"],
    )


def init_state():
    defaults = {
        "logged_in": False,
        "student_id": None,
        "full_name": None,
        "show_auth": False,
        "quiz_questions": None,
        "quiz_id": None,
        "quiz_result": None,
        "tutor_messages": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def start_new_quiz():
    st.session_state.quiz_questions = random.sample(questions, 10)
    st.session_state.quiz_id = str(uuid.uuid4())


init_state()


# =========================================================
# LANDING PAGE
# =========================================================

if not st.session_state.logged_in and not st.session_state.show_auth:
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] {display:none;}
        .stApp {
            background:
                linear-gradient(rgba(245,243,236,.48), rgba(245,243,236,.70)),
                url('https://images.unsplash.com/photo-1470252649378-9c29740c9fa8?auto=format&fit=crop&w=2200&q=85')
                center/cover fixed;
        }
        .main .block-container {max-width:1280px; padding-top:1.7rem;}
        .landing-title {
            font-family:'Instrument Serif',serif;
            color:#172C22;
            font-size:clamp(3.8rem,8vw,7.2rem);
            line-height:.94;
            letter-spacing:-.04em;
            text-align:center;
            max-width:980px;
            margin:5.5rem auto 1.2rem;
        }
        .landing-title em {color:#54715C; font-weight:400;}
        .landing-copy {
            max-width:590px;
            margin:0 auto;
            text-align:center;
            color:#435348;
            font-size:1rem;
            line-height:1.85;
        }
        .landing-meta {
            text-align:center;
            color:#6F7D70;
            font-size:.66rem;
            letter-spacing:.2em;
            text-transform:uppercase;
            margin-top:5.2rem;
        }
        div[data-testid="stButton"] > button {
            border-radius:100px !important;
            min-height:3rem;
            padding:.7rem 1.6rem !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    nav_l, nav_m, nav_r = st.columns([1.2, 2, 1.2])
    with nav_l:
        st.markdown('<div class="brand-wordmark">PyMentor<sup style="font:600 .55rem DM Sans">®</sup></div>', unsafe_allow_html=True)
    with nav_m:
        st.markdown(
            '<div style="text-align:center;padding-top:.6rem;color:#46584A;font-size:.7rem;font-weight:700;letter-spacing:.18em;">LEARN　 TRACK　 GUIDE</div>',
            unsafe_allow_html=True,
        )
    with nav_r:
        if st.button("Sign in  ↗", key="landing_signin"):
            st.session_state.show_auth = True
            st.rerun()

    st.markdown(
        """
        <div class="landing-title">Master Python with<br><em>personalized</em> mentorship.</div>
        <div class="landing-copy">
            A more thoughtful way to learn Python. Build strong foundations,
            practise with focused quizzes, and understand your progress with
            a personal AI learning companion.
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, cta_col, _ = st.columns([1.2, 1, 1.2])
    with cta_col:
        st.write("")
        if st.button("Begin your learning journey  →", key="landing_begin", use_container_width=True):
            st.session_state.show_auth = True
            st.rerun()

    st.markdown('<div class="landing-meta">A calmer, clearer way to learn code · Built for curious minds</div>', unsafe_allow_html=True)
    st.stop()


# =========================================================
# AUTHENTICATION
# =========================================================

if not st.session_state.logged_in:
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] {display:none;}
        .stApp {
            background:
                radial-gradient(circle at 12% 12%, #E5EBDD 0, transparent 35%),
                var(--paper);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    _, auth_col, _ = st.columns([1, 2, 1])
    with auth_col:
        st.markdown('<div class="brand-wordmark">PyMentor</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-kicker" style="margin-top:1.4rem;">YOUR PERSONAL LEARNING SPACE</div>', unsafe_allow_html=True)
        st.markdown('<div class="display-title" style="font-size:3.3rem;color:#1C3B2D;line-height:1.02;">Make progress,<br>one concept at a time.</div>', unsafe_allow_html=True)
        st.write("Sign in to continue your learning journey, or create an account to get started.")
        st.write("")

        if st.button("← Back to home", key="auth_back"):
            st.session_state.show_auth = False
            st.rerun()

        login_tab, register_tab = st.tabs(["Sign in", "Create account"])

        with login_tab:
            st.write("")
            with st.form("login_form", clear_on_submit=False):
                identifier = st.text_input("Username or email", placeholder="Enter your username or email")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                login_button = st.form_submit_button("Sign in to PyMentor", use_container_width=True)

            if login_button:
                if not identifier.strip() or not password:
                    st.error("Enter both your username/email and password.")
                else:
                    try:
                        account = authenticate_account(identifier.strip(), password)
                        if account:
                            st.session_state.logged_in = True
                            st.session_state.student_id = account["student_id"]
                            st.session_state.full_name = account["full_name"]
                            st.session_state.show_auth = False
                            st.session_state.tutor_messages = []
                            st.rerun()
                        else:
                            st.error("Those login details don't match. Please try again.")
                    except Exception as error:
                        st.error(f"Login failed. Check your database connection. Details: {error}")

        with register_tab:
            st.write("")
            with st.form("register_form", clear_on_submit=True):
                full_name = st.text_input("Full name", placeholder="Your name")
                username = st.text_input("Username", placeholder="Choose a username")
                email = st.text_input("Email address", placeholder="you@example.com")
                new_password = st.text_input("Create password", type="password")
                confirm_password = st.text_input("Confirm password", type="password")
                register_button = st.form_submit_button("Create my account", use_container_width=True)

            if register_button:
                if not all([full_name.strip(), username.strip(), email.strip(), new_password, confirm_password]):
                    st.error("Please complete every field.")
                elif new_password != confirm_password:
                    st.error("Your passwords don't match.")
                else:
                    try:
                        create_account(full_name.strip(), username.strip(), email.strip(), new_password)
                        st.success("Your account is ready. Switch to Sign in to continue.")
                    except ValueError as error:
                        st.error(str(error))
                    except Exception as error:
                        st.error(f"Could not create your account. Please check your connection. Details: {error}")

    st.stop()


# =========================================================
# LOGGED-IN APP SHELL
# =========================================================

student_id = st.session_state.student_id
student_name = st.session_state.full_name or "Learner"

with st.sidebar:
    st.markdown('<div class="brand-wordmark">PyMentor<span style="font:600 .6rem DM Sans;color:#A1845C;">®</span></div>', unsafe_allow_html=True)
    st.caption("YOUR PYTHON LEARNING SPACE")
    st.divider()
    st.markdown(f"**{student_name}**")
    st.caption("Personal learning account")
    page = st.radio(
        "Workspace",
        ["Overview", "Practice quiz", "AI tutor"],
        label_visibility="visible",
    )
    st.divider()
    st.markdown(
        '<div style="font-size:.72rem;line-height:1.7;color:#7B877C;">LEARN AT YOUR PACE<br>Build understanding through<br>practice and reflection.</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    if st.button("Log out", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


# =========================================================
# OVERVIEW / DASHBOARD
# =========================================================

if page == "Overview":
    st.markdown('<div class="eyebrow">YOUR LEARNING OVERVIEW</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="display-title" style="font-size:3.5rem;line-height:1.02;">Welcome back, {student_name.split()[0]}.</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted-copy">Small, consistent steps turn into meaningful progress. Here is how your Python practice is going.</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="hero-panel">
            <div class="hero-kicker">A little progress, every day</div>
            <div class="hero-heading">Understand more.<br>Build with confidence.</div>
            <div class="hero-sub">Use your quiz history to spot strengths, revisit topics that need attention, and keep moving forward at your own pace.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        history = get_session_history(student_id)
        topic_data = get_topic_history(student_id)
    except Exception as error:
        st.error(f"Could not load your learning data: {error}")
        st.stop()

    if history.empty:
        st.markdown('<div class="section-kicker">YOUR FIRST MILESTONE</div>', unsafe_allow_html=True)
        st.subheader("Your learning story starts here.")
        st.write("Complete your first 10-question quiz. Your scores, topic strengths, and progress will appear here.")
        if st.button("Take your first quiz  →"):
            start_new_quiz()
            st.session_state.page_override = "Practice quiz"
            st.rerun()
        st.stop()

    history["total"] = pd.to_numeric(history["total"], errors="coerce").fillna(0)
    history["correct"] = pd.to_numeric(history["correct"], errors="coerce").fillna(0)
    history["accuracy"] = (history["correct"] / history["total"].replace(0, pd.NA) * 100).fillna(0)

    total_sessions = len(history)
    total_questions = int(history["total"].sum())
    total_correct = int(history["correct"].sum())
    overall_accuracy = total_correct / total_questions * 100 if total_questions else 0
    latest_accuracy = float(history.iloc[-1]["accuracy"])
    delta = None
    if total_sessions > 1:
        delta = latest_accuracy - float(history.iloc[-2]["accuracy"])

    st.markdown('<div class="section-kicker">AT A GLANCE</div>', unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Quiz sessions", total_sessions)
    m2.metric("Questions practised", total_questions)
    m3.metric("Overall accuracy", f"{overall_accuracy:.0f}%")
    m4.metric("Latest quiz", f"{latest_accuracy:.0f}%", delta=f"{delta:+.0f} pts" if delta is not None else None)

    st.divider()
    left, right = st.columns([1.55, 1])
    with left:
        st.markdown('<div class="section-kicker">YOUR CONSISTENCY</div>', unsafe_allow_html=True)
        st.subheader("Learning progress")
        chart = history[["created_at", "accuracy"]].copy()
        chart["created_at"] = pd.to_datetime(chart["created_at"], errors="coerce")
        chart = chart.dropna(subset=["created_at"]).set_index("created_at")
        if not chart.empty:
            st.line_chart(chart, y="accuracy", y_label="Accuracy (%)", height=280)
        else:
            st.info("Your progress chart will appear after another quiz.")
    with right:
        st.markdown('<div class="section-kicker">LATEST RESULT</div>', unsafe_allow_html=True)
        st.subheader("Your current level")
        st.markdown(f'<div class="display-title" style="font-size:4.2rem;color:#234C3B;">{latest_accuracy:.0f}<span style="font:500 1.3rem DM Sans;color:#718076;"> / 100</span></div>', unsafe_allow_html=True)
        st.progress(min(max(latest_accuracy / 100, 0), 1))
        if latest_accuracy >= 80:
            st.write("You're building strong foundations. Keep challenging yourself.")
        elif latest_accuracy >= 55:
            st.write("You're making progress. A little more focused practice will help.")
        else:
            st.write("Give the fundamentals another pass. Every attempt is useful.")

    st.divider()
    st.markdown('<div class="section-kicker">KNOW YOUR TOPICS</div>', unsafe_allow_html=True)
    st.subheader("Topic-wise performance")

    if topic_data.empty:
        st.info("Topic insights will appear after your next quiz.")
    else:
        topic_data["created_at"] = pd.to_datetime(topic_data["created_at"], errors="coerce")
        topic_data["total"] = pd.to_numeric(topic_data["total"], errors="coerce").fillna(0)
        topic_data["correct"] = pd.to_numeric(topic_data["correct"], errors="coerce").fillna(0)
        latest_topics = (
            topic_data.sort_values("created_at", ascending=False)
            .drop_duplicates(subset=["topic"])
            .copy()
        )
        latest_topics["accuracy"] = (
            latest_topics["correct"] / latest_topics["total"].replace(0, pd.NA) * 100
        ).fillna(0)
        topic_cols = st.columns(2)
        for index, (_, row) in enumerate(latest_topics.iterrows()):
            with topic_cols[index % 2]:
                with st.container(border=True):
                    st.markdown(f"**{row['topic']}**")
                    st.markdown(f"<span style='color:#8B967F;font-size:.8rem'>{row['correct']:.0f} of {row['total']:.0f} correct</span>", unsafe_allow_html=True)
                    st.progress(min(max(float(row["accuracy"]) / 100, 0), 1))
                    st.caption(f"{float(row['accuracy']):.0f}% accuracy")
                    if row["accuracy"] < 50:
                        st.caption("Focus area · revisit the basics")
                    elif row["accuracy"] < 75:
                        st.caption("Developing · keep practising")
                    else:
                        st.caption("Strength · ready for a challenge")

    st.divider()
    st.markdown('<div class="section-kicker">RECENT ACTIVITY</div>', unsafe_allow_html=True)
    st.subheader("Quiz history")
    display = history.copy()
    display["Date"] = pd.to_datetime(display["created_at"], errors="coerce").dt.strftime("%d %b %Y, %I:%M %p")
    display["Score"] = display["correct"].astype(int).astype(str) + " / " + display["total"].astype(int).astype(str)
    display["Accuracy"] = display["accuracy"].round(0).astype(int).astype(str) + "%"
    st.dataframe(
        display[["Date", "Score", "Accuracy"]].iloc[::-1],
        hide_index=True,
        use_container_width=True,
    )


# =========================================================
# PRACTICE QUIZ
# =========================================================

elif page == "Practice quiz":
    st.markdown('<div class="eyebrow">PRACTICE · TEST YOUR UNDERSTANDING</div>', unsafe_allow_html=True)
    st.markdown('<div class="display-title" style="font-size:3.5rem;line-height:1.02;">A little practice goes a long way.</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted-copy">Ten questions, selected at random from your Python topic bank. Take your time and focus on understanding.</div>', unsafe_allow_html=True)

    if not st.session_state.quiz_questions:
        start_new_quiz()

    quiz_questions = st.session_state.quiz_questions
    quiz_id = st.session_state.quiz_id

    top_a, top_b = st.columns([1, 1])
    with top_a:
        st.markdown('<div class="section-kicker">YOUR SESSION</div>', unsafe_allow_html=True)
        st.write("10 questions · Mixed topics · One attempt")
    with top_b:
        st.markdown('<div style="text-align:right;color:#8A927F;font-size:.8rem;padding-top:.2rem;">Answer all questions, then submit your work.</div>', unsafe_allow_html=True)

    with st.form("python_quiz_form"):
        for index, question in enumerate(quiz_questions):
            st.markdown(
                f'<div class="question-number">QUESTION {index + 1:02d} &nbsp; / &nbsp; 10</div>',
                unsafe_allow_html=True,
            )
            st.markdown(f"### {question['question']}")
            st.caption(f"TOPIC  ·  {question['topic']}     |     LEVEL  ·  {question.get('difficulty', 'Practice')}")
            st.text_input(
                "Your answer",
                key=f"quiz_answer_{quiz_id}_{index}",
                placeholder="Type your answer here…",
                label_visibility="collapsed",
            )
            if index < len(quiz_questions) - 1:
                st.markdown("<hr style='margin:1.2rem 0;border-color:#E8E8DF;'>", unsafe_allow_html=True)

        submitted = st.form_submit_button("Submit my answers  →", use_container_width=True)

    if submitted:
        try:
            session_id = create_session(student_name, student_id)
            score = 0
            topic_results = {}

            for index, question in enumerate(quiz_questions):
                answer = st.session_state.get(f"quiz_answer_{quiz_id}_{index}", "")
                correct = evaluate_answer(answer, question["answer"])
                save_attempt(student_name, question["topic"], correct, session_id)

                topic = question["topic"]
                if topic not in topic_results:
                    topic_results[topic] = {"correct": 0, "total": 0}
                topic_results[topic]["total"] += 1
                if correct:
                    score += 1
                    topic_results[topic]["correct"] += 1

            total = len(quiz_questions)
            st.session_state.quiz_result = {
                "score": score,
                "total": total,
                "percentage": score / total * 100,
                "topics": topic_results,
            }
            st.session_state.last_submitted_quiz_id = quiz_id
            start_new_quiz()
            st.rerun()
        except Exception as error:
            st.error(f"We couldn't save this quiz. Please try again. Details: {error}")

    result = st.session_state.get("quiz_result")
    if result:
        st.divider()
        st.markdown('<div class="section-kicker">YOUR LATEST RESULT</div>', unsafe_allow_html=True)
        st.subheader("Quiz complete.")
        r1, r2, r3 = st.columns(3)
        r1.metric("Your score", f"{result['score']} / {result['total']}")
        r2.metric("Accuracy", f"{result['percentage']:.0f}%")
        r3.metric("Questions", result["total"])
        st.progress(result["percentage"] / 100)
        if result["percentage"] >= 80:
            st.success("Excellent work. You're developing a strong understanding.")
        elif result["percentage"] >= 50:
            st.info("Good effort. Review the topics below and keep practising.")
        else:
            st.warning("This is a useful starting point. Revisit the basics and try again.")

        st.markdown("#### Topic feedback")
        feedback_cols = st.columns(2)
        for index, (topic, data) in enumerate(result["topics"].items()):
            accuracy = data["correct"] / data["total"] * 100 if data["total"] else 0
            with feedback_cols[index % 2]:
                with st.container(border=True):
                    st.write(f"**{topic}**")
                    st.progress(accuracy / 100)
                    st.caption(f"{data['correct']} / {data['total']} correct · {accuracy:.0f}%")
        if st.button("Start another quiz  →"):
            st.session_state.quiz_result = None
            start_new_quiz()
            st.rerun()


# =========================================================
# AI TUTOR
# =========================================================

elif page == "AI tutor":
    st.markdown('<div class="eyebrow">YOUR PERSONAL PYTHON GUIDE</div>', unsafe_allow_html=True)
    st.markdown('<div class="display-title" style="font-size:3.5rem;line-height:1.02;">Ask. Explore. Understand.</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted-copy">Ask a Python question and get a clear, beginner-friendly explanation. You can ask follow-up questions too.</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="hero-panel" style="padding:1.3rem 1.6rem;">
            <div class="hero-kicker">A good place to start</div>
            <div style="color:#31503D;font-size:1rem;line-height:1.8;">
                “Explain Python loops with a simple example” ·
                “What is the difference between a list and a tuple?” ·
                “Help me understand this error”
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "tutor_messages" not in st.session_state:
        st.session_state.tutor_messages = []

    for message in st.session_state.tutor_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask PyMentor a Python question…")
    if prompt:
        st.session_state.tutor_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking through your question…"):
                try:
                    answer = ask_tutor(prompt)
                    st.markdown(answer)
                    st.session_state.tutor_messages.append({"role": "assistant", "content": answer})
                except Exception as error:
                    error_message = f"I couldn't answer just now. Please try again. Details: {error}"
                    st.error(error_message)
                    st.session_state.tutor_messages.append({"role": "assistant", "content": error_message})

    if st.session_state.tutor_messages:
        if st.button("Clear conversation"):
            st.session_state.tutor_messages = []
            st.rerun()


# =========================================================
# FOOTER
# =========================================================

st.markdown(
    '<div class="footer-note">PYMENTOR &nbsp; · &nbsp; BUILT FOR CURIOUS MINDS</div>',
    unsafe_allow_html=True,
)
