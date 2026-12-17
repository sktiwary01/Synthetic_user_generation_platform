import random
import pandas as pd

#Feature Testing
features = [
    "free Delivery",
    "Cash on Delivery",
    "AI Recommendations"
]
def test_features(user):
    results = []
    for feature in features:

        if user["budget"] == "Low":
            rating = random.randint(3, 5)
        elif user["budget"] == "High":
            rating = random.randint(1, 5)
        else:
            rating = random.randint(2, 5)
        results.append({
            "feature": feature,
            "rating": rating
        })
    return results
