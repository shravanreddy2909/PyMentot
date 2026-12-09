
def recommend_topics(topic_scores):

    for topic, data in topic_scores.items():

        percentage = (
            data["correct"] / data["total"]
        ) * 100

        if percentage < 50:
            print("Practice more:", topic)

        elif percentage < 75:
            print("Needs improvement:", topic)

        else:
            print("Good progress:", topic)
