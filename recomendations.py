def recomend_topics(topic_scores):

    print("\n===== PERSONALIZED PRACTICE PLAN =====")

    for topic, data in topic_scores.items():

        accuracy = (data["correct"] / data["total"]) * 100

        print("\nTopic:", topic)
        print("Accuracy:", round(accuracy, 2), "%")

        if accuracy < 50:
            print("Level: Weak")
            print("Action: Revise the basics and solve 5 easy questions.")

        elif accuracy < 75:
            print("Level: Improving")
            print("Action: Solve 5 intermediate questions.")

        else:
            print("Level: Strong")
            print("Action: Try 3 advanced questions.")