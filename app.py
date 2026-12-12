
import random
import sqlite3
import uuid

import pandas as pd
import streamlit as st

from database import (
    create_database,
    create_account,
    authenticate_account,
    create_session,
    save_attempt,
)

from questions import questions
from evaluator import evaluate_answer
from ai_tutor import ask_tutor


DB_NAME = "pymentor.db"


# ---------- PAGE CONFIGURATION ----------

st.set_page_config(
    page_title="PyMentor",
    page_icon="🎓",
    layout="wide"
)

create_database()


# ---------- DATABASE HISTORY FUNCTIONS ----------

def get_session_history(student_id):
    """Return quiz sessions belonging only to the logged-in student."""

    conn = sqlite3.connect(DB_NAME)

    try:
        query = """
            SELECT
                s.session_id,
                s.created_at,
                COUNT(a.id) AS total,
                COALESCE(SUM(a.is_correct), 0) AS correct
            FROM sessions s
            LEFT JOIN attempts a
                ON s.session_id = a.session_id
            WHERE s.student_id = ?
            GROUP BY s.session_id, s.created_at
            ORDER BY s.created_at ASC
        """

        return pd.read_sql_query(
            query,
            conn,
            params=(student_id,)
        )

    finally:
        conn.close()


def get_topic_history(student_id):
    """Return topic performance belonging only to the logged-in student."""

    conn = sqlite3.connect(DB_NAME)

    try:
        query = """
            SELECT
                a.topic,
                a.session_id,
                s.created_at,
                COUNT(a.id) AS total,
                COALESCE(SUM(a.is_correct), 0) AS correct
            FROM attempts a
            JOIN sessions s
                ON a.session_id = s.session_id
            WHERE s.student_id = ?
            GROUP BY
                a.topic,
                a.session_id,
                s.created_at
            ORDER BY s.created_at DESC
        """

        return pd.read_sql_query(
            query,
            conn,
            params=(student_id,)
        )

    finally:
        conn.close()


# ---------- AUTHENTICATION ----------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "student_id" not in st.session_state:
    st.session_state.student_id = None

if "full_name" not in st.session_state:
    st.session_state.full_name = None


# ---------- LOGIN AND REGISTRATION ----------

if not st.session_state.logged_in:

    st.title("🎓 PyMentor")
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

                except (ValueError, sqlite3.IntegrityError) as error:
                    st.error(str(error))

                except sqlite3.Error:
                    st.error(
                        "A database error occurred. Please try again."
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

    except sqlite3.Error as error:

        st.error(
            f"Database error: {error}"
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
        "PyMentor | Built with Python, SQLite, Pandas and Streamlit"
    )
