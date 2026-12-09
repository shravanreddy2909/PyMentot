
from sklearn.tree import DecisionTreeClassifier

# Sample training data
# Features: accuracy, attempts, time_taken, hints_used

X = [
    [20, 3, 120, 5],
    [30, 4, 100, 4],
    [40, 3, 90, 3],
    [50, 5, 80, 3],
    [60, 4, 70, 2],
    [70, 3, 60, 2],
    [80, 3, 50, 1],
    [90, 2, 40, 0],
    [95, 2, 30, 0],
    [35, 5, 110, 5],
    [85, 3, 45, 1],
    [55, 4, 75, 2]
]

# 1 = Needs practice
# 0 = Doing well

y = [
    1, 1, 1, 1, 0, 0,
    0, 0, 0, 1, 0, 0
]

# Create and train model
model = DecisionTreeClassifier(random_state=42)

model.fit(X, y)


def predict_student(accuracy, attempts, time_taken, hints_used):

    prediction = model.predict([
        [accuracy, attempts, time_taken, hints_used]
    ])

    if prediction[0] == 1:
        return "Needs more practice"

    return "Doing well"


# Test prediction
result = predict_student(40, 4, 100, 4)

print("ML Prediction:", result)
