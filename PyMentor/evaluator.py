
def evaluate_answer(user_answer, correct_answer):

    if user_answer.strip().lower() == correct_answer.strip().lower():
        return True
    else:
        return False
