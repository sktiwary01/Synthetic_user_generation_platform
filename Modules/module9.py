import pandas as pd
from module6 import test_features

# Store feedback from 50 synthetic users
def generate_feedback(users):

    feedback = []
    for i, user in enumerate(users):

        # Generate feature ratings from Module 6
        feature_results = test_features(user["persona"])

        # Store each user's ratings
        for result in feature_results:
            feedback.append({
                "user": f"user {i + 1}",
                "feature": result["feature"],
                "rating": result["rating"]
            })

    # Convert feedback into a DataFrame
    df = pd.DataFrame(feedback)

    # Calculate average rating of each feature
    summary = df.groupby("feature")["rating"].mean()

    return feedback



# import pandas as pd
# feedback = [
#     {"user" : "user 1", "feature": " Free Delivery", "rating":5},
#     {"user": "user 2", "feature" : "Free Delivery", "rating" : 4},
#     {"user": "user 3", "feature" : "Cash on Delivery", "rating" : 5},
#     {"user": "user 4", "feature" : "AI Recomendations", "rating" : 3},
#     {"user": "user 5", "feature" : "Cash on Delivery", "rating" : 4}
# ]

# df = pd.DataFrame(feedback)
# summary = df.groupby("feature")["rating"].mean()
# print(summary)