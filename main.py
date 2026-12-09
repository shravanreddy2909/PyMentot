
from questions import questions
from evaluator import evaluate_answer
from database import create_database, save_attempt, get_topic_performance
from student import register_student
from ml_model import predict_student

create_database()

student_name = register_student()

score = 0

for i in questions:

    print("\nTopic:", i["topic"])
    print("Question:", i["question"])

    user_answer = input("Your answer: ")

    result = evaluate_answer(user_answer, i["answer"])

    save_attempt(student_name, i["topic"], result)

    if result:
        print("Correct!")
        score += 1
    else:
        print("Wrong!")

total = len(questions)
percentage = (score / total) * 100

print("\nYour score:", score, "/", total)
print("Percentage:", round(percentage, 2), "%")

print("\n===== AI LEARNING RECOMMENDATIONS =====")

records = get_topic_performance(student_name)

for topic, correct, total_questions in records:

    accuracy = (correct / total_questions) * 100

    recommendation = predict_student(accuracy, total_questions)

    print("\nTopic:", topic)
    print("Accuracy:", roundj
    (accuracy, 2), "%")
    print("Recommendation:", recommendation)
