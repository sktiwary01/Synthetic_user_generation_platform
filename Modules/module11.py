# Exploratory data analysis of the experiment results
# creating standalone module for data analysis and visualization

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

conn = sqlite3.connect("synthetic_users.db")

feedback = pd.read_sql_query(
    "SELECT * FROM feedback", conn
)

users = pd.read_sql_query(
    "SELECT * FROM users", conn
)

conn.close()

print("\nDATASET OVERVIEW")
print(feedback.head())

print("\nDATASET INFORMATION")
print(feedback.describe())

print("\nAVERAGE FEATURE RATINGS")
print(feedback.groupby("feature")["rating"].mean())

print("\nFEEDBACK DISTRIBUTION")
print(feedback["rating"].value_counts().sort_index())

sns.set_theme(style="whitegrid")

plt.figure(figsize=(9, 5))
sns.barplot(data=feedback, x="feature", y="rating",
            errorbar=None)
plt.title("Average Rating of Product Features")
plt.xlabel("Product Features")
plt.ylabel("Average Rating")
plt.ylim(0, 5)
plt.tight_layout()
plt.savefig("feature_ratings.png")
plt.show()

plt.figure(figsize=(8, 5))
sns.countplot(data=feedback, x="rating")
plt.title("Distribution of User Ratings")
plt.xlabel("Rating")
plt.ylabel("Number of Ratings")
plt.tight_layout()
plt.savefig("rating_distribution.png")
plt.show()

plt.figure(figsize=(8, 5))
sns.heatmap(
    feedback.pivot_table(
        index="user_id",
        columns="feature",
        values="rating",
        aggfunc="mean"
    ),
    annot=True,
    cmap="YlGnBu",
    vmin=1,
    vmax=5
)
plt.title("User Feedback Heatmap")
plt.tight_layout()
plt.savefig("feedback_heatmap.png")
plt.show()

plt.figure(figsize=(7, 5))
sns.histplot(data=feedback, x="rating",
             bins=5, discrete=True)
plt.title("Rating Frequency Distribution")
plt.xlabel("Rating")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig("rating_histogram.png")
plt.show()

print("\nDATA ANALYSIS COMPLETED!")
print("All graphs saved successfully.")