import json
import sqlite3
from datetime import datetime
from statistics import mean

# MODULE 10: EXPERIMENT REPORT & DATABASE

from module1 import generate_persona
from module2 import generate_behavior
from module3 import UserMemory
from module4 import generate_psychology
from module5 import generate_answer
from module7 import simulate_journey
from module9 import generate_feedback

# experiment details

EXPERIMENT_ID = 101
PRODUCT = "Online Shopping App"
NUMBER_OF_USERS = 50

# Generate and collect synthetic users
users = []
question = "What do you expect from this product?"

for i in range(NUMBER_OF_USERS):
    persona = generate_persona()
    behavior = generate_behavior(persona)
    psychology = generate_psychology()
    answer = generate_answer(question, persona)

    journey = []

    if simulate_journey is not None:
        try:
            journey = simulate_journey(persona)
        except Exception as error:
            print("Journey simulation skipped:", error)

    memory_data = []

    if UserMemory is not None:
        memory = UserMemory()
        memory.add_memory(question, answer)
        memory_data = memory.show_memory()

    user_data = {
        "user_id": f"user_{i + 1}",
        "persona": persona,
        "behavior": behavior,
        "psychology": psychology,
        "answer": answer,
        "journey": journey,
        "memory": memory_data
    }

    users.append(user_data)

print(f"\nTotal synthetic users generated: {len(users)}")

print("\n" + "=" * 50)
print("     SYNTHETIC USER GENERATION PLATFORM")
print("=" * 50)


# 3. generate and collect user data

feedback = generate_feedback(users)
feature_results = feedback



# 4. feature testing

print("\nFEATURE TESTING COMPLETED")
print("Total feature evaluations:", len(feature_results))


#5. feedback analysis
feedback_summary = {}

for item in feedback:
    feature = item["feature"]
    rating = item["rating"]
    if feature not in feedback_summary:
        feedback_summary[feature] = []
    feedback_summary[feature].append(rating)

print("\nAVERAGE FEATURE RATINGS")
average_ratings = {}

for feature, ratings in feedback_summary.items():
    average_rating = round(mean(ratings), 2)
    average_ratings[feature] = average_rating
    print(feature, ":", average_rating)



# 6. create experiment report
experiment = {
    "experiment_id": EXPERIMENT_ID,
    "product": PRODUCT,
    "number_of_users": len(users),
    "status": "Completed",
    "result": average_ratings,
    "created_at": datetime.now().isoformat()
}

#7 Save experiment information in JSON
with open("experiment.json", "w") as file:
    json.dump(experiment, file, indent=4, default=str)
print("\nExperiment report saved successfully!")


#8. create SQLite database and tables
conn = sqlite3.connect("synthetic_users.db")
cursor = conn.cursor()

# Users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id TEXT PRIMARY KEY,
    persona TEXT,
    behavior TEXT,
    psychology TEXT,
    answer TEXT,
    journey TEXT,
    memory TEXT
)
""")


# Feedback table
cursor.execute("""
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT,
    feature TEXT,
    rating INTEGER
)
""")


# Feature testing table
cursor.execute("""
CREATE TABLE IF NOT EXISTS feature_tests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feature TEXT,
    rating INTEGER
)
""")


# Experiment table
cursor.execute("""
CREATE TABLE IF NOT EXISTS experiments (
    experiment_id INTEGER PRIMARY KEY,
    product TEXT,
    number_of_users INTEGER,
    status TEXT,
    result TEXT,
    created_at TEXT
)
""")


# 9.insert synthetic users into SQLite
for user in users:
    cursor.execute("""
    INSERT OR REPLACE INTO users
    (user_id, persona, behavior, psychology,
     answer, journey, memory)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        user["user_id"],
        json.dumps(user["persona"], default=str),
        str(user["behavior"]),
        json.dumps(user["psychology"], default=str),
        user["answer"],
        json.dumps(user["journey"], default=str),
        json.dumps(user["memory"], default=str)
    ))




# 10. insert feedback into SQLite
for item in feedback:
    cursor.execute("""
    INSERT INTO feedback (user_id, feature, rating)
    VALUES (?, ?, ?)
    """, (
        item["user"],
        item["feature"],
        item["rating"]
    ))


# 11. Insert feature testing results
for result in feature_results:

    cursor.execute("""
    INSERT INTO feature_tests (feature, rating)
    VALUES (?, ?)
    """, (
        result["feature"],
        result["rating"]
    ))



# 12. insert experiment details into sqlite
cursor.execute("""
INSERT OR REPLACE INTO experiments
(experiment_id, product, number_of_users,
 status, result, created_at)
VALUES (?, ?, ?, ?, ?, ?)
""", (
    experiment["experiment_id"],
    experiment["product"],
    experiment["number_of_users"],
    experiment["status"],
    json.dumps(experiment["result"]),
    experiment["created_at"]
))
conn.commit()
conn.close()




# 13. final report
print("\n" + "=" * 50)
print("          FINAL EXPERIMENT REPORT")
print("=" * 50)

print("Experiment ID :", EXPERIMENT_ID)
print("Product       :", PRODUCT)
print("Users         :", len(users))
print("Status        :", "Completed")

print("\nFiles Created:")
print("1. experiment.json")
print("2. synthetic_users.db")

print("\nDatabase and tables created successfully!")

print("\n" + "=" * 50)
print("       PROJECT EXECUTION COMPLETED")
print("=" * 50)


# Complete workflow
# 1. Generate 50 synthetic users: Create different user 
# profiles with characteristics such as age, occupation, interests, budget and behaviour.

# 2. Collect user information: Generate their psychology, answers to questions,
#  customer journeys and memory.

# 3. Test product features: Test features of the online shopping application, 
# such as Free Delivery, Cash on Delivery and AI Recommendations. Collect ratings or 
# responses for those features.

# 4. Analyze customer feedback: Calculate the average ratings of different features 
# to understand which features users like and which need improvement.

# 5. Generate experiment report: Prepare a summary containing the experiment 
# ID, product name, number of users, status and feature ratings.

# 6. Store the results: Save the experiment report in JSON and store user information, 
# feedback, feature testing results and experiment details in SQLite.