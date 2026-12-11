
from questions import questions
from evaluator import evaluate_answer
from database import (
    create_database,
    create_session,
    save_attempt,
    get_topic_performance
    
)
from analystics import compare_progress, compare_topic_progress
from student import register_student
from ml_model import predict_student
from recomendations import recomend_topics

from database import (
    create_database,
    create_session,
    save_attempt,
    get_topic_performance,
    get_student_history,
    get_topic_history
)

# STEP 1: Initialize database
create_database()

# STEP 2: Register student
student_name = register_student()

# STEP 3: Create unique quiz session
session_id = create_session(student_name)

print("\n================================")
print("       WELCOME TO PYMENTOR")
print("================================")
print("Student:", student_name)
print("Session ID:", session_id)


# STEP 4: Start quiz
score = 0
total = len(questions)

for question in questions:

    print("\nTopic:", question["topic"])
    print("Question:", question["question"])

    user_answer = input("Your answer: ")

    result = evaluate_answer(
        user_answer,
        question["answer"]
    )

    # Save answer with session ID
    save_attempt(
        student_name,
        question["topic"],
        result,
        session_id
    )

    if result:
        print("Correct!")
        score += 1
    else:
        print("Wrong!")
        print("Correct answer:", question["answer"])


# STEP 5: Display quiz result
percentage = (score / total) * 100 if total > 0 else 0

print("\n================================")
print("          QUIZ RESULTS")
print("================================")

print("Score:", score, "/", total)
print("Percentage:", round(percentage, 2), "%")


# STEP 6: Get current session performance
records = get_topic_performance(
    student_name,
    session_id
)

topic_scores = {}

print("\n===== ML LEARNING PREDICTIONS =====")

for topic, correct, total_questions in records:

    accuracy = (correct / total_questions) * 100

    topic_scores[topic] = {
        "correct": correct,
        "total": total_questions
    }

    recommendation = predict_student(
        accuracy,
        total_questions
    )

    print("\nTopic:", topic)
    print("Accuracy:", round(accuracy, 2), "%")
    print("ML Prediction:", recommendation)




recomend_topics(topic_scores)


print("\n===== QUIZ COMPLETED =====")
print("Your session has been saved successfully!")
print("\n===== STUDENT LEARNING HISTORY =====")

history = get_student_history(student_name)

if not history:
    print("No previous quiz history found.")
else:
    for session, date, total, correct in history:
        percentage = (correct / total) * 100

        print("\nDate:", date)
        print("Session:", session[:8])
        print("Score:", correct, "/", total)
        print("Percentage:", round(percentage, 2), "%")
compare_progress(history)
topic_history = get_topic_history(student_name)

compare_topic_progress(topic_history)