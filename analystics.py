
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
