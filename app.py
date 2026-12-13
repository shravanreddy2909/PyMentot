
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



# ---------- PAGE CONFIGURATION ----------

st.set_page_config(
    page_title="PyMentor",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: #F5F2E9;
    color: #26352D;
    font-family: 'Inter', sans-serif;
}

/* Main content spacing */
.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

/* Headings */
h1, h2, h3 {
    color: #183D30 !important;
    font-weight: 700 !important;
    letter-spacing: -0.5px;
}

/* Paragraphs */
p, label, .stMarkdown {
    color: #35483D;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #E5E9DF;
    border-right: 1px solid #D5DDD2;
}

/* ALL APP BUTTONS: deep green with warm cream text */
.stButton > button,
.stFormSubmitButton > button,
div[data-testid="stButton"] button,
div[data-testid="stFormSubmitButton"] button,
button[kind="primary"],
button[kind="secondary"],
button[data-testid="stBaseButton-primary"],
button[data-testid="stBaseButton-secondary"] {
    background: #174D3A !important;
    background-color: #174D3A !important;
    color: #F5EBD8 !important;
    -webkit-text-fill-color: #F5EBD8 !important;
    border: 1px solid #174D3A !important;
    border-radius: 10px !important;
    padding: 0.60rem 1.25rem !important;
    font-weight: 600 !important;
    opacity: 1 !important;
    box-shadow: 0 2px 5px rgba(15, 45, 34, 0.12) !important;
    transition: background-color 180ms ease, border-color 180ms ease,
                color 180ms ease, transform 180ms ease,
                box-shadow 180ms ease !important;
}

/* Keep nested Streamlit button labels cream as well */
.stButton > button *,
.stFormSubmitButton > button *,
div[data-testid="stButton"] button *,
div[data-testid="stFormSubmitButton"] button * {
    color: #F5EBD8 !important;
    -webkit-text-fill-color: #F5EBD8 !important;
    opacity: 1 !important;
    background-color: transparent !important;
}

/* Smooth hover effect across the logged-in app and auth screens */
.stButton > button:hover,
.stFormSubmitButton > button:hover,
div[data-testid="stButton"] button:hover,
div[data-testid="stFormSubmitButton"] button:hover,
button[kind="primary"]:hover,
button[kind="secondary"]:hover,
button[data-testid="stBaseButton-primary"]:hover,
button[data-testid="stBaseButton-secondary"]:hover {
    background: #0D382A !important;
    background-color: #0D382A !important;
    color: #F5EBD8 !important;
    -webkit-text-fill-color: #F5EBD8 !important;
    border-color: #0D382A !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 7px 16px rgba(13, 56, 42, 0.22) !important;
}

.stButton > button:hover *,
.stFormSubmitButton > button:hover *,
div[data-testid="stButton"] button:hover *,
div[data-testid="stFormSubmitButton"] button:hover * {
    color: #F5EBD8 !important;
    -webkit-text-fill-color: #F5EBD8 !important;
    background-color: transparent !important;
}

/* Accessible keyboard focus */
.stButton > button:focus-visible,
.stFormSubmitButton > button:focus-visible {
    outline: 3px solid #C6A978 !important;
    outline-offset: 3px !important;
}

/* Input fields */
.stTextInput input,
.stTextArea textarea {
    background-color: #FFFFFF;
    color: #26352D;
    border: 1px solid #D5DDD2;
    border-radius: 9px;
}

/* Tabs */
.stTabs [data-baseweb="tab"] {
    color: #52665A;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    color: #183D30 !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 20px;
    border: 1px solid #E1E5DC;
    border-radius: 14px;
}

/* Progress bars */
.stProgress > div > div > div {
    background-color: #285641;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #E1E5DC;
    border-radius: 12px;
}

/* Dividers */
hr {
    border-color: #DCE2D8;
}

/* Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-radius: 14px;
    border-color: #E1E5DC;
}

/* Remove excessive top decoration */
[data-testid="stHeader"] {
    background-color: transparent;
}

</style>
""", unsafe_allow_html=True)

create_database()


# ---------- SUPABASE DATABASE HISTORY FUNCTIONS ----------

def _history_records_to_dataframe(records, columns):
    """
    Convert Supabase history results into the DataFrame shape
    already used by the dashboard.

    Supports either tuple/list rows or dictionaries returned
    by a Supabase query helper.
    """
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

    return pd.DataFrame(normalized, columns=columns)


def get_session_history(student_id):
    """Return only the logged-in student's quiz sessions."""
    records = get_student_sessions(student_id)
    return _history_records_to_dataframe(
        records,
        ["session_id", "created_at", "total", "correct"]
    )


def get_topic_history(student_id):
    """Return only the logged-in student's topic performance."""
    records = get_student_topic_history(student_id)
    return _history_records_to_dataframe(
        records,
        ["topic", "session_id", "created_at", "total", "correct"]
    )


# ---------- AUTHENTICATION ----------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "student_id" not in st.session_state:
    st.session_state.student_id = None

if "full_name" not in st.session_state:
    st.session_state.full_name = None


# ---------- LOGIN AND REGISTRATION ----------


# ---------- CINEMATIC LANDING PAGE ----------

if "show_auth" not in st.session_state:
    st.session_state.show_auth = False

if not st.session_state.logged_in and not st.session_state.show_auth:

    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&display=swap');

    .stApp {
        background: #EAF0F2 !important;
        font-family: 'Inter', sans-serif;
    }

    [data-testid="stSidebar"] {
        display: none;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .main .block-container {
        max-width: 1280px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        position: relative;
        z-index: 2;
    }

    .pm-video-background {
        position: fixed;
        inset: 0;
        z-index: 0;
        overflow: hidden;
        pointer-events: none;
        background: #EAF0F2;
    }

    .pm-video-background video {
        width: 100%;
        height: 100%;
        object-fit: cover;
        opacity: 0.65;
    }

    .pm-video-overlay {
        position: absolute;
        inset: 0;
        background: rgba(255,255,255,0.48);
    }

    .pm-brand {
        font-family: 'Instrument Serif', serif;
        font-size: 34px;
        color: #0F172A;
        line-height: 1;
    }

    .pm-brand sup {
        font-family: 'Inter', sans-serif;
        font-size: 11px;
    }

    .pm-nav {
        display: flex;
        justify-content: center;
        gap: 34px;
        padding-top: 10px;
    }

    .pm-nav span {
        font-family: 'Inter', sans-serif;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 1.5px;
        color: #263746;
    }

    .pm-hero {
        min-height: 67vh;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        padding: 50px 20px 20px;
    }

    .pm-hero h1 {
        font-family: 'Instrument Serif', serif !important;
        font-size: clamp(54px, 7vw, 88px) !important;
        font-weight: 400 !important;
        line-height: 0.98 !important;
        letter-spacing: -2px;
        color: #0F172A !important;
        max-width: 950px;
        margin: 0 auto;
    }

    .pm-hero h1 em {
        font-style: italic;
    }

    .pm-description {
        max-width: 600px;
        margin: 20px auto 0;
        padding: 20px 24px;
        background: rgba(255, 255, 255, 0.86);
        border-radius: 10px;
        color: #334155 !important;
        font-family: 'Inter', sans-serif;
        font-size: 15px;
        line-height: 1.8;
        text-align: center;
        position: relative;
        z-index: 2;
    }

    .pm-footer {
        text-align: center;
        font-size: 11px;
        letter-spacing: 3px;
        color: #334155;
        opacity: 0.7;
        padding: 20px;
    }

    /* Landing-page Streamlit buttons */
    div[data-testid="stButton"] > button {
        background-color: #080808 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 1px solid #080808 !important;
        border-radius: 100px !important;
        padding: 14px 30px !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        opacity: 1 !important;
        transition: background-color 0.2s ease, transform 0.2s ease !important;
    }

    /* Streamlit may wrap the button label in nested elements.
       Set only the text colour here; do not paint those elements black. */
    div[data-testid="stButton"] > button *,
    div[data-testid="stButton"] > button p,
    div[data-testid="stButton"] > button span,
    div[data-testid="stButton"] > button div {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
        background-color: transparent !important;
    }

    div[data-testid="stButton"] > button:hover {
        background-color: #292929 !important;
        border-color: #292929 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        transform: translateY(-1px);
    }

    div[data-testid="stButton"] > button:hover *,
    div[data-testid="stButton"] > button:hover p,
    div[data-testid="stButton"] > button:hover span,
    div[data-testid="stButton"] > button:hover div {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        background-color: transparent !important;
    }

    @media(max-width: 700px) {
        .pm-nav {
            display: none;
        }

        .pm-hero h1 {
            font-size: 50px !important;
        }

        .pm-description {
            font-size: 14px;
            padding: 16px 18px;
        }
    }
    </style>

    <div class="pm-video-background">
        <video autoplay muted loop playsinline>
            <source
                src="https://designerstephen.github.io/public-assets/videos/serene-art-hero.mp4"
                type="video/mp4">
        </video>
        <div class="pm-video-overlay"></div>
    </div>
    """, unsafe_allow_html=True)

    # Navigation
    nav_left, nav_center, nav_right = st.columns([1, 2, 1])

    with nav_left:
        st.markdown(
            '<div class="pm-brand">PyMentor<sup>®</sup></div>',
            unsafe_allow_html=True
        )

    with nav_center:
        st.markdown("""
        <div class="pm-nav">
            <span>LEARN</span>
            <span>TRACK</span>
            <span>GUIDE</span>
        </div>
        """, unsafe_allow_html=True)

    with nav_right:
        if st.button("Start Learning", key="nav_start"):
            st.session_state.show_auth = True
            st.rerun()

    # Hero section
    st.markdown("""
    <section class="pm-hero">
        <h1>Master Python with <em>Personalized</em> Mentorship</h1>
    </section>
    """, unsafe_allow_html=True)

    # Keep the description in a separate, simple HTML block.
    st.markdown(
        '<div class="pm-description">Experience a more personal way to learn Python.'
        '<br>Build your foundations, practise with interactive quizzes,'
        '<br>and understand your progress with PyMentor.</div>',
        unsafe_allow_html=True
    )

    # Actual Streamlit button, connected to authentication
    left, center, right = st.columns([1, 1.5, 1])

    with center:
        if st.button(
            "Begin Your Python Journey  →",
            key="hero_start"
        ):
            st.session_state.show_auth = True
            st.rerun()

    st.markdown("""
    <div class="pm-footer">
        ENGINEERED FOR THE MODERN DEVELOPER
    </div>
    """, unsafe_allow_html=True)

    st.stop()


# ---------- LOGIN AND REGISTRATION ----------

if not st.session_state.logged_in:

    st.markdown("""
    <style>
    [data-testid="stSidebar"] {
        display: none;
    }

    .stApp {
        background: #F7F7F4;
    }

    h1, h2, h3 {
        color: #142B35;
    }
    </style>
    """, unsafe_allow_html=True)

    if st.button("← Back to Home"):
        st.session_state.show_auth = False
        st.rerun()

    st.title("PyMentor")
    st.caption("Your Personal Python Learning Assistant")

    login_tab, register_tab = st.tabs(
        ["Login", "Register"]
    )

    # ---------- LOGIN ----------

    with login_tab:

        st.subheader("Welcome Back!")

        with st.form("login_form"):

            identifier = st.text_input(
                "Username or Email"
            )

            password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button(
                "Login",
                type="primary"
            )

        if login_button:

            if not identifier.strip() or not password:
                st.error(
                    "Please enter your username/email and password."
                )

            else:
                account = authenticate_account(
                    identifier.strip(),
                    password
                )

                if account:

                    st.session_state.logged_in = True
                    st.session_state.student_id = account["student_id"]
                    st.session_state.full_name = account["full_name"]
                    st.session_state.show_auth = False

                    st.success("Login successful!")
                    st.rerun()

                else:
                    st.error(
                        "Invalid username/email or password."
                    )

    # ---------- REGISTRATION ----------

    with register_tab:

        st.subheader("Create Your Account")

        with st.form("register_form"):

            full_name = st.text_input("Full Name")
            username = st.text_input("Choose Username")
            email = st.text_input("Email Address")

            new_password = st.text_input(
                "Create Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            register_button = st.form_submit_button(
                "Create Account",
                type="primary"
            )

        if register_button:

            if not all([
                full_name.strip(),
                username.strip(),
                email.strip(),
                new_password,
                confirm_password
            ]):
                st.error("Please fill in all fields.")

            elif new_password != confirm_password:
                st.error("Passwords do not match.")

            else:
                try:
                    create_account(
                        full_name.strip(),
                        username.strip(),
                        email.strip(),
                        new_password
                    )

                    st.success(
                        "Account created successfully! Please log in."
                    )

                except ValueError as error:
                    st.error(str(error))

                except Exception as error:
                    st.error(
                        f"Could not create your account. Please check your Supabase connection and try again. Details: {error}"
                    )

    st.stop()



# ---------- LOGGED-IN USER ----------

student_id = st.session_state.student_id
student_name = st.session_state.full_name

st.sidebar.success(
    f"Logged in as {student_name}"
)

if st.sidebar.button("Logout"):

    # Clear all user and quiz state before logging out.
    for key in list(st.session_state.keys()):
        del st.session_state[key]

    st.rerun()


# ---------- NAVIGATION ----------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a page",
    ["Dashboard", "Take Quiz", "AI Tutor"]
)


# ==================================================
# TAKE QUIZ
# ==================================================

if page == "Take Quiz":

    st.title("🧠 PyMentor Python Quiz")

    st.write(f"Welcome, {student_name}!")
    st.write("Test your Python knowledge.")

    # Create a new quiz only when one does not exist.
    if "quiz_questions" not in st.session_state:

        st.session_state.quiz_questions = random.sample(
            questions,
            10
        )

        st.session_state.quiz_id = str(uuid.uuid4())

    quiz_questions = st.session_state.quiz_questions
    quiz_id = st.session_state.quiz_id

    with st.form("python_quiz_form"):

        st.subheader("Answer the questions")

        answers = []

        for index, question in enumerate(quiz_questions):

            st.markdown(f"### Question {index + 1}")

            st.write("Topic:", question["topic"])
            st.write(question["question"])

            answer = st.text_input(
                "Your answer",
                key=f"quiz_answer_{quiz_id}_{index}"
            )

            answers.append(answer)

        submitted = st.form_submit_button(
            "Submit Quiz",
            type="primary"
        )

    if submitted:

        session_id = create_session(
            student_name,
            student_id
        )

        score = 0
        topic_results = {}

        for index, question in enumerate(quiz_questions):

            correct = evaluate_answer(
                answers[index],
                question["answer"]
            )

            # Save each answer under this student's quiz session.
            save_attempt(
                student_name,
                question["topic"],
                correct,
                session_id
            )

            topic = question["topic"]

            if topic not in topic_results:
                topic_results[topic] = {
                    "correct": 0,
                    "total": 0
                }

            topic_results[topic]["total"] += 1

            if correct:
                score += 1
                topic_results[topic]["correct"] += 1

        total = len(quiz_questions)
        percentage = (score / total) * 100

        st.session_state.quiz_result = {
            "score": score,
            "total": total,
            "percentage": percentage,
            "topics": topic_results
        }

        # Generate a different quiz for the next attempt.
        # A new quiz ID also gives the answer fields fresh keys.
        st.session_state.quiz_questions = random.sample(
            questions,
            10
        )

        st.session_state.quiz_id = str(uuid.uuid4())

        st.rerun()

    # ---------- DISPLAY RESULTS ----------

    result = st.session_state.get("quiz_result")

    if result:

        st.divider()
        st.subheader("🏆 Your Quiz Results")

        col1, col2 = st.columns(2)

        col1.metric(
            "Your Score",
            f'{result["score"]} / {result["total"]}'
        )

        col2.metric(
            "Accuracy",
            f'{result["percentage"]:.2f}%'
        )

        st.progress(
            result["percentage"] / 100
        )

        st.subheader("Topic-wise Feedback")

        for topic, data in result["topics"].items():

            accuracy = (
                data["correct"] / data["total"]
            ) * 100

            st.write(
                f"**{topic}: {accuracy:.2f}%**"
            )

            if accuracy < 50:
                st.warning(
                    "Revise the basics and practise more."
                )

            elif accuracy < 75:
                st.info(
                    "Good progress. Keep practising."
                )

            else:
                st.success(
                    "Strong performance. Try harder questions."
                )


# ==================================================
# AI TUTOR
# ==================================================

elif page == "AI Tutor":

    st.title("🤖 PyMentor AI Tutor")

    st.write(
        "Your personal Python learning assistant."
    )

    st.divider()

    question = st.text_area(
        "Ask your Python question:",
        placeholder=(
            "Example: Explain Python loops with an example."
        )
    )

    if st.button(
        "Ask PyMentor",
        type="primary"
    ):

        if not question.strip():

            st.warning("Please enter a question.")

        else:

            with st.spinner("PyMentor is thinking..."):

                try:
                    answer = ask_tutor(question)

                    st.subheader(
                        "💡 PyMentor's Explanation"
                    )

                    st.markdown(answer)

                except Exception as error:
                    st.error(
                        f"Something went wrong: {error}"
                    )


# ==================================================
# DASHBOARD
# ==================================================

else:

    st.title("🎓 PyMentor Dashboard")

    st.caption(
        "Your Personal Python Learning Assistant"
    )

    st.subheader(
        f"Welcome, {student_name}!"
    )

    try:
        # Both queries use the authenticated student ID.
        history = get_session_history(student_id)
        topic_data = get_topic_history(student_id)

    except Exception as error:

        st.error(
            f"Could not load your Supabase data: {error}"
        )

        st.stop()

    if history.empty:

        st.info(
            "You have no quiz history yet. "
            "Complete your first quiz to see your progress here."
        )

    else:

        # ---------- CALCULATE STATISTICS ----------

        history["accuracy"] = (
            history["correct"]
            / history["total"].replace(0, pd.NA)
        ) * 100

        history["accuracy"] = (
            history["accuracy"].fillna(0)
        )

        total_sessions = len(history)

        total_questions = int(
            history["total"].sum()
        )

        total_correct = int(
            history["correct"].sum()
        )

        overall_accuracy = (
            total_correct / total_questions * 100
            if total_questions > 0 else 0
        )

        latest_score = float(
            history.iloc[-1]["accuracy"]
        )

        if total_sessions >= 2:

            previous_score = float(
                history.iloc[-2]["accuracy"]
            )

            score_difference = (
                latest_score - previous_score
            )

        else:
            score_difference = None

        # ---------- TOP METRICS ----------

        st.divider()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Sessions",
            total_sessions
        )

        col2.metric(
            "Questions Attempted",
            total_questions
        )

        col3.metric(
            "Overall Accuracy",
            f"{overall_accuracy:.2f}%"
        )

        col4.metric(
            "Latest Accuracy",
            f"{latest_score:.2f}%",
            delta=(
                f"{score_difference:+.2f} percentage points"
                if score_difference is not None else None
            )
        )

        # ---------- LEARNING HISTORY ----------

        st.divider()

        st.subheader("📈 Learning Progress")

        chart_data = history[
            ["created_at", "accuracy"]
        ].copy()

        chart_data["created_at"] = pd.to_datetime(
            chart_data["created_at"]
        )

        chart_data = chart_data.set_index(
            "created_at"
        )

        st.line_chart(
            chart_data,
            y="accuracy",
            x_label="Quiz Date",
            y_label="Accuracy (%)"
        )

        # ---------- TOPIC ANALYTICS ----------

        st.divider()

        st.subheader(
            "📚 Topic-wise Performance"
        )

        if topic_data.empty:

            st.info(
                "No topic performance data available yet."
            )

        else:

            latest_topics = (
                topic_data
                .sort_values(
                    "created_at",
                    ascending=False
                )
                .drop_duplicates(
                    subset=["topic"]
                )
                .copy()
            )

            latest_topics["accuracy"] = (
                latest_topics["correct"]
                / latest_topics["total"]
            ) * 100

            display_topics = latest_topics[
                [
                    "topic",
                    "correct",
                    "total",
                    "accuracy"
                ]
            ].copy()

            display_topics.columns = [
                "Topic",
                "Correct Answers",
                "Total Questions",
                "Accuracy (%)"
            ]

            col1, col2 = st.columns([2, 1])

            with col1:

                st.bar_chart(
                    display_topics.set_index(
                        "Topic"
                    )["Accuracy (%)"],
                    y_label="Accuracy (%)"
                )

            with col2:

                st.dataframe(
                    display_topics,
                    hide_index=True,
                    use_container_width=True
                )

            # ---------- PERSONALIZED RECOMMENDATIONS ----------

            st.divider()

            st.subheader(
                "💡 Personalized Practice Plan"
            )

            for _, row in display_topics.iterrows():

                topic = row["Topic"]
                accuracy = float(
                    row["Accuracy (%)"]
                )

                with st.container(border=True):

                    st.write(f"**{topic}**")

                    st.progress(
                        accuracy / 100
                    )

                    st.write(
                        f"Accuracy: {accuracy:.2f}%"
                    )

                    if accuracy < 50:

                        st.warning(
                            "Weak topic: Revise the basics "
                            "and solve 5 easy questions."
                        )

                    elif accuracy < 75:

                        st.info(
                            "Improving: Practise 5 "
                            "intermediate questions."
                        )

                    else:

                        st.success(
                            "Strong topic: Try 3 "
                            "advanced questions."
                        )

        # ---------- SESSION HISTORY ----------

        st.divider()

        st.subheader(
            "🕒 Quiz Session History"
        )

        history_display = history.copy()

        history_display["Session"] = (
            history_display["session_id"]
            .astype(str)
            .str[:8]
        )

        history_display["Date"] = (
            history_display["created_at"]
        )

        history_display["Score"] = (
            history_display["correct"].astype(str)
            + " / "
            + history_display["total"].astype(str)
        )

        history_display["Accuracy"] = (
            history_display["accuracy"].round(2).astype(str)
            + "%"
        )

        st.dataframe(
            history_display[
                [
                    "Date",
                    "Session",
                    "Score",
                    "Accuracy"
                ]
            ].iloc[::-1],
            hide_index=True,
            use_container_width=True
        )

    # ---------- FOOTER ----------

    st.divider()

    st.caption(
        "PyMentor | Built with Python, Supabase, Pandas and Streamlit"
    )
