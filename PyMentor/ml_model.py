from sklearn.tree import DecisionTreeClassifier

X = [
    [20, 3], [30, 4], [35, 5], [40, 3],
    [45, 6], [50, 4], [60, 5], [65, 3],
    [70, 6], [80, 4], [90, 5], [95, 3]
]

# 1 = Needs practice, 0 = Doing well
y = [1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0]

model = DecisionTreeClassifier(max_depth=3, random_state=42)
model.fit(X, y)

def predict_student(accuracy, questions_answered):
    prediction = model.predict([[accuracy, questions_answered]])

    if prediction[0] == 1:
        return "Needs more practice"
    else:
        return "Doing well"