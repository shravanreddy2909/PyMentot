
from database import save_result

def register_student():
    name = input("Enter your name: ")
    return name


def save_student_performance(name, score, total, percentage):
    topic = "General Python"

    save_result(name, topic, score, total, percentage)

    print("Student performance saved successfully!")
