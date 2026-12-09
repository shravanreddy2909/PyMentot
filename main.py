
from questions import questions
from evaluator import evaluate_answer
from database import create_database
from student import register_student, save_student_performance

score = 0

print("================================")
print("       WELCOME TO PYMENTOR")
print("================================")
create_database()

student_name = register_student()

print("Welcome to PyMentor,", student_name)
results = []
for i in questions:

    print("\nTopic:", i["topic"])
    print("Question:", i["question"])

    user_answer = input("Your answer: ")

    result = evaluate_answer(user_answer, i["answer"])

    if result:
        print("Correct!")
        score += 1
    else:
        print("Incorrect!")
        print("Correct answer:", i["answer"])
    results.append({
    "topic": i["topic"],
    "correct": result
})

total = len(questions)
percentage = (score / total) * 100

print("\n========== RESULTS ==========")
print("Score:", score, "/", total)
print("Percentage:", round(percentage, 2), "%")
save_student_performance(
    student_name,
    score,
    total,
    percentage
)
from analystics import calculate_topic_performance

print("\nTOPIC PERFORMANCE")

calculate_topic_performance(results)