import random
import sqlite3
import pandas as pd
import streamlit as st
from questions import questions
from evaluator import evaluate_answer
from database import create_database, create_session, save_attempt
from ai_tutor import ask_tutor
DB_NAME = "pymentor.db"

st.set_page_config(
    page_title="PyMentor Dashboard",
    page_icon="🎓",
    layout="wide"
)
create_database()


# ---------- DATABASE FUNCTIONS ----------

def get_students():
    conn = sqlite3.connect(DB_NAME)

    try:
        query = """
            SELECT DISTINCT student_name
            FROM sessions
            ORDER BY student_name
        """
        return pd.read_sql_query(query, conn)["student_name"].tolist()
    finally:
        conn.close()


def get_session_history(name):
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
            WHERE s.student_name = ?
            GROUP BY s.session_id, s.created_at
            ORDER BY s.created_at ASC
        """

        return pd.read_sql_query(
            query, conn, params=(name,)
        )
    finally:
        conn.close()


def get_topic_history(name):
    conn = sqlite3.connect(DB_NAME)

    try:
        query = """
            SELECT
                a.topic,
                a.session_id,
                s.created_at,
                COUNT(*) AS total,
                SUM(a.is_correct) AS correct
            FROM attempts a
            JOIN sessions s
                ON a.session_id = s.session_id
            WHERE a.student_name = ?
            GROUP BY a.topic, a.session_id, s.created_at
            ORDER BY s.created_at DESC
        """

        return pd.read_sql_query(
            query, conn, params=(name,)
        )
    finally:
        conn.close()


# ---------- DASHBOARD DESIGN ----------

st.title("🎓 PyMentor")
st.caption("Your Personal Python Learning Assistant")


st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a page",
    ["Dashboard", "Take Quiz", "AI Tutor"]
)


if  page == "Take Quiz":

    st.title("🧠 PyMentor Python Quiz")
    st.write("Test your Python knowledge!")

    student_name = st.text_input("Enter your name")

    # Select 10 random questions only once per quiz
    if "quiz_questions" not in st.session_state:
        st.session_state["quiz_questions"] = random.sample(questions, 10)

    quiz_questions = st.session_state["quiz_questions"]

    with st.form("python_quiz_form"):

        st.subheader("Answer the questions")

        answers = []

        for index, question in enumerate(quiz_questions):

            st.write(f"### Question {index + 1}")
            st.write("Topic:", question["topic"])
            st.write(question["question"])

            answer = st.text_input(
                "Your answer",
                key=f"quiz_answer_{index}"
            )

            answers.append(answer)

        submitted = st.form_submit_button(
            "Submit Quiz",
            type="primary"
        )

    if submitted:

        if not student_name.strip():
            st.error("Please enter your name.")

        else:
            session_id = create_session(student_name.strip())

            score = 0
            topic_results = {}

            for index, question in enumerate(quiz_questions):

                correct = evaluate_answer(
                    answers[index],
                    question["answer"]
                )

                save_attempt(
                    student_name.strip(),
                    question["topic"],
                    correct,
                    session_id
                )

                if question["topic"] not in topic_results:
                    topic_results[question["topic"]] = {
                        "correct": 0,
                        "total": 0
                    }

                topic_results[question["topic"]]["total"] += 1

                if correct:
                    score += 1
                    topic_results[question["topic"]]["correct"] += 1

            total = len(quiz_questions)
            percentage = (score / total * 100) if total else 0

            st.session_state["quiz_result"] = {
                "name": student_name.strip(),
                "score": score,
                "total": total,
                "percentage": percentage,
                "topics": topic_results
            }

            # Prepare a fresh quiz for the next attempt
            st.session_state["quiz_questions"] = random.sample(questions, 10)

            for index in range(10):
                st.session_state.pop(f"quiz_answer_{index}", None)

            st.rerun()

    # Display results
    result = st.session_state.get("quiz_result")

    if result:
        st.divider()
        st.subheader("🏆 Your Quiz Results")

        st.metric(
            "Your Score",
            f'{result["score"]} / {result["total"]}'
        )

        st.metric(
            "Accuracy",
            f'{result["percentage"]:.2f}%'
        )

        st.progress(result["percentage"] / 100)

        st.subheader("Topic-wise Feedback")

        for topic, data in result["topics"].items():

            accuracy = data["correct"] / data["total"] * 100

            st.write(f"**{topic}: {accuracy:.2f}%**")

            if accuracy < 50:
                st.warning("Revise the basics and practise more.")
            elif accuracy < 75:
                st.info("Good progress. Keep practising.")
            else:
                st.success("Strong performance. Try harder questions.")

    st.stop()

if page == "AI Tutor":

    st.title("🤖 PyMentor AI Tutor")
    st.write("Your personal Python learning assistant.")

    st.divider()

    question = st.text_area(
        "Ask your Python question:",
        placeholder="Example: Explain Python loops with an example."
    )

    if st.button("Ask PyMentor", type="primary"):

        if not question.strip():
            st.warning("Please enter a question.")

        else:
            with st.spinner("PyMentor is thinking..."):

                try:
                    answer = ask_tutor(question)

                    st.subheader("💡 PyMentor's Explanation")
                    st.markdown(answer)

                except Exception as error:
                    st.error(f"Something went wrong: {error}")

    st.stop()

  

try:
    students = get_students()

    if not students:
        st.warning("No student sessions found. Complete a quiz using main.py first.")
        st.stop()

    student_name = st.sidebar.selectbox(
        "Select Student",
        students
    )

    history = get_session_history(student_name)
    topic_data = get_topic_history(student_name)

except sqlite3.Error as error:
    st.error(f"Database error: {error}")
    st.stop()

if history.empty:
    st.info("No quiz history available.")
    st.stop()

# Calculate statistics
history["accuracy"] = (
    history["correct"] / history["total"].replace(0, pd.NA)
) * 100

history["accuracy"] = history["accuracy"].fillna(0)

total_sessions = len(history)
total_questions = int(history["total"].sum())
total_correct = int(history["correct"].sum())

overall_accuracy = (
    total_correct / total_questions * 100
    if total_questions > 0 else 0
)

latest_score = history.iloc[-1]["accuracy"]

if total_sessions >= 2:
    previous_score = history.iloc[-2]["accuracy"]
    score_difference = latest_score - previous_score
else:
    score_difference = None

# ---------- TOP METRICS ----------

st.subheader(f"Welcome, {student_name}!")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Sessions", total_sessions)
col2.metric("Questions Attempted", total_questions)
col3.metric("Overall Accuracy", f"{overall_accuracy:.2f}%")

col4.metric(
    "Latest Accuracy",
    f"{latest_score:.2f}%",
    delta=(
        f"{score_difference:+.2f} percentage points"
        if score_difference is not None else None
    )
)

st.divider()

# ---------- LEARNING HISTORY ----------

st.subheader("📈 Learning Progress")

chart_data = history[
    ["created_at", "accuracy"]
].copy()

chart_data["created_at"] = pd.to_datetime(
    chart_data["created_at"]
)

chart_data = chart_data.set_index("created_at")

st.line_chart(
    chart_data,
    y="accuracy",
    x_label="Quiz Date",
    y_label="Accuracy (%)"
)

# ---------- TOPIC ANALYTICS ----------

st.divider()
st.subheader("📚 Topic-wise Performance")

if topic_data.empty:
    st.info("No topic performance data available.")
else:
    latest_topics = (
        topic_data.sort_values("created_at", ascending=False)
        .drop_duplicates(subset=["topic"])
        .copy()
    )

    latest_topics["accuracy"] = (
        latest_topics["correct"] /
        latest_topics["total"] * 100
    )

    display_topics = latest_topics[
        ["topic", "correct", "total", "accuracy"]
    ].copy()

    display_topics.columns = [
        "Topic", "Correct Answers",
        "Total Questions", "Accuracy (%)"
    ]

    col1, col2 = st.columns([2, 1])

    with col1:
        st.bar_chart(
            display_topics.set_index("Topic")["Accuracy (%)"],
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
    st.subheader("💡 Personalized Practice Plan")

    for _, row in display_topics.iterrows():
        topic = row["Topic"]
        accuracy = row["Accuracy (%)"]

        with st.container(border=True):
            st.write(f"**{topic}**")
            st.progress(float(accuracy) / 100)
            st.write(f"Accuracy: {accuracy:.2f}%")

            if accuracy < 50:
                st.warning(
                    "Weak topic: Revise basics and solve 5 easy questions."
                )
            elif accuracy < 75:
                st.info(
                    "Improving: Solve 5 intermediate questions."
                )
            else:
                st.success(
                    "Strong topic: Try 3 advanced questions."
                )

# ---------- SESSION HISTORY ----------

st.divider()
st.subheader("🕒 Quiz Session History")

history_display = history.copy()

history_display["Session"] = (
    history_display["session_id"].str[:8]
)

history_display["Date"] = history_display["created_at"]

history_display["Score"] = (
    history_display["correct"].astype(str)
    + " / "
    + history_display["total"].astype(str)
)

history_display["Accuracy"] = (
    history_display["accuracy"].round(2).astype(str) + "%"
)

st.dataframe(
    history_display[
        ["Date", "Session", "Score", "Accuracy"]
    ].iloc[::-1],
    hide_index=True,
    use_container_width=True
)

st.divider()

st.caption(
    "PyMentor | Built with Python, SQLite, Pandas and Streamlit"
)
