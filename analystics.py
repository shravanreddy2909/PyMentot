
def calculate_topic_performance(results):

    topic_scores = {}

    for result in results:

        topic = result["topic"]

        if topic not in topic_scores:
            topic_scores[topic] = {
                "correct": 0,
                "total": 0
            }

        topic_scores[topic]["total"] += 1

        if result["correct"]:
            topic_scores[topic]["correct"] += 1

    for topic, data in topic_scores.items():

        percentage = (
            data["correct"] / data["total"]
        ) * 100

        print(topic, ":", round(percentage, 2), "%")
def compare_progress(history):
    if len(history) < 2:
        print("Complete at least 2 quizzes to track improvement.")
        return

    latest = history[0]
    previous = history[1]

    latest_score = (latest[3] / latest[2]) * 100
    previous_score = (previous[3] / previous[2]) * 100

    difference = latest_score - previous_score

    print("\n===== PROGRESS ANALYSIS =====")

    print("Previous Score:", round(previous_score, 2), "%")
    print("Latest Score:", round(latest_score, 2), "%")

    if difference > 0:
        print("Status: Improving!")
    elif difference < 0:
        print("Status: Declining")
    else:
        print("Status: No change")

    print("Difference:", round(difference, 2), "percentage points")
def compare_topic_progress(history):

    topic_data = {}

    for record in history:
        topic = record[0]
        session_id = record[1]
        correct = record[3]
        total = record[4]

        accuracy = (correct / total) * 100

        if topic not in topic_data:
            topic_data[topic] = []

        topic_data[topic].append({
            "session": session_id,
            "accuracy": accuracy
        })

    print("\n===== TOPIC-WISE PROGRESS =====")

    for topic, sessions in topic_data.items():

        if len(sessions) < 2:
            print("\nTopic:", topic)
            print("Not enough history to compare.")
            continue

        latest = sessions[0]["accuracy"]
        previous = sessions[1]["accuracy"]

        difference = latest - previous

        print("\nTopic:", topic)
        print("Previous Accuracy:", round(previous, 2), "%")
        print("Latest Accuracy:", round(latest, 2), "%")

        if difference > 0:
            print("Status: Improving")
        elif difference < 0:
            print("Status: Declining")
        else:
            print("Status: Stable")

        print("Difference:", round(difference, 2), "percentage points")