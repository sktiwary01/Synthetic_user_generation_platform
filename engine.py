"""Generation, storage and analysis for synthetic user experiments."""

import json
import os
import random
import sqlite3
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DB_FILE = os.path.join(DATA_DIR, "synthetic_users.db")
JSON_FILE = os.path.join(DATA_DIR, "experiment.json")
QUESTION = "What do you expect from this product?"
FEATURES = ["Free Delivery", "Cash on Delivery", "AI Recommendations"]

FIRST = ["Aarav", "Ananya", "Rohan", "Priya", "Kabir", "Meera", "Vikram", "Sneha",
         "Arjun", "Isha", "Nikhil", "Pooja", "Rahul", "Neha", "Siddharth", "Kavya"]
LAST = ["Sharma", "Verma", "Iyer", "Singh", "Patel", "Nair", "Gupta", "Reddy",
        "Das", "Khan", "Mehta", "Joshi", "Rao", "Kumar", "Bose", "Chopra"]
CITIES = ["Patna", "Delhi", "Mumbai", "Bengaluru", "Pune", "Kolkata", "Lucknow", "Jaipur"]
OCCUPATIONS = {  # name: (min age, max age, behaviour)
    "Student": (18, 26, "Price conscious"),
    "Software Engineer": (23, 45, "Technology focused"),
    "Business Owner": (28, 60, "Value focused"),
    "Teacher": (24, 58, "Convenience focused"),
    "Homemaker": (24, 60, "Convenience focused"),
}
INTERESTS = ["Technology", "Shopping", "Education", "Finance", "Healthcare"]
LEVELS = ["Low", "Medium", "High"]
ANSWERS = {
    "Price conscious": ["Affordable pricing, and I always look for discounts and deals.",
                        "Low prices and coupons matter most. I won't pay extra for delivery."],
    "Technology focused": ["The latest tech and advanced features. I want it to feel smart.",
                           "A fast app with good personalisation. I'd try new features early."],
    "Value focused": ["Good value for money and reliable, high quality products.",
                      "I compare quality against price and stick with what lasts."],
    "Convenience focused": ["Something simple that saves me time, with easy returns.",
                            "Quick checkout and dependable delivery. I don't want to fuss."],
}


# ---------------------------------------------------------------- generation
def build_user(n):
    occupation = random.choice(list(OCCUPATIONS))
    lo, hi, behavior = OCCUPATIONS[occupation]
    budget = random.choices(LEVELS, weights=[4, 4, 2] if occupation == "Student" else [2, 4, 3])[0]
    psychology = {
        "risk_taking": random.choice(LEVELS),
        "price_sensitivity": "High" if budget == "Low" and random.random() < .7 else random.choice(LEVELS),
        "brand_loyalty": random.choice(LEVELS),
        "technology_adoption": "High" if behavior == "Technology focused" and random.random() < .7
                               else random.choice(LEVELS),
    }
    answer = random.choice(ANSWERS[behavior])
    return {
        "user_id": f"U{n:03d}",
        "name": f"{random.choice(FIRST)} {random.choice(LAST)}",
        "age": random.randint(lo, hi),
        "city": random.choice(CITIES),
        "occupation": occupation,
        "budget": budget,
        "behavior": behavior,
        "interests": random.sample(INTERESTS, 2),
        "psychology": psychology,
        "answer": answer,
        "memory": [{"question": QUESTION, "answer": answer}],
        "journey": (["Open app", "Search product"]
                    + (["Check discounts"] if budget == "Low" else [])
                    + ["Compare prices", "Add to cart", "Checkout", "Payment"]),
    }


def rate(user, feature):
    """1-5 rating that depends on who the user is, plus some noise."""
    p, score = user["psychology"], 3.2
    if feature == "Free Delivery":
        score += .8 * (user["behavior"] == "Price conscious") + .4 * (user["budget"] == "Low")
    elif feature == "Cash on Delivery":
        score += .6 * (p["price_sensitivity"] == "High") + .4 * (p["technology_adoption"] == "Low") \
                 - .6 * (user["behavior"] == "Technology focused")
    else:
        score += .9 * (user["behavior"] == "Technology focused") \
                 + .5 * (p["technology_adoption"] == "High") - .6 * (p["technology_adoption"] == "Low")
    return max(1, min(5, round(score + random.gauss(0, .8))))


# ------------------------------------------------------------------- storage
def connect():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def run_experiment(experiment_id, product, count, seed=0):
    if seed:
        random.seed(seed)
    users = [build_user(i) for i in range(1, count + 1)]
    feedback = [(u["user_id"], f, rate(u, f)) for u in users for f in FEATURES]
    result = {f: round(sum(r for _, ff, r in feedback if ff == f) / count, 2) for f in FEATURES}
    experiment = {"experiment_id": experiment_id, "product": product, "number_of_users": count,
                  "status": "Completed", "result": result,
                  "created_at": datetime.now().isoformat(timespec="seconds")}

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(JSON_FILE, "w") as fh:
        json.dump(experiment, fh, indent=2)

    conn = connect()
    conn.executescript("""
        DROP TABLE IF EXISTS users; DROP TABLE IF EXISTS feedback; DROP TABLE IF EXISTS experiments;
        CREATE TABLE users (user_id TEXT PRIMARY KEY, name TEXT, age INT, city TEXT, occupation TEXT,
            budget TEXT, behavior TEXT, interests TEXT, psychology TEXT, answer TEXT, journey TEXT, memory TEXT);
        CREATE TABLE feedback (user_id TEXT, feature TEXT, rating INT);
        CREATE TABLE experiments (experiment_id INT, product TEXT, number_of_users INT, status TEXT,
            result TEXT, created_at TEXT);""")
    conn.executemany("INSERT INTO users VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", [
        (u["user_id"], u["name"], u["age"], u["city"], u["occupation"], u["budget"], u["behavior"],
         json.dumps(u["interests"]), json.dumps(u["psychology"]), u["answer"],
         json.dumps(u["journey"]), json.dumps(u["memory"])) for u in users])
    conn.executemany("INSERT INTO feedback VALUES (?,?,?)", feedback)
    conn.execute("INSERT INTO experiments VALUES (?,?,?,?,?,?)",
                 (experiment_id, product, count, "Completed", json.dumps(result), experiment["created_at"]))
    conn.commit()
    conn.close()
    return experiment


def get_experiment():
    if not os.path.exists(DB_FILE):
        return None
    conn = connect()
    try:
        row = conn.execute("SELECT * FROM experiments").fetchone()
    except sqlite3.OperationalError:
        return None
    finally:
        conn.close()
    return dict(row, result=json.loads(row["result"])) if row else None


# ------------------------------------------------------------------ analysis
def _where(budget, occupation):
    sql, args = "", []
    for col, vals in (("budget", budget), ("occupation", occupation)):
        if vals:
            sql += f" AND u.{col} IN ({','.join('?' * len(vals))})"
            args += vals
    return sql, args


def summary(budget=(), occupation=()):
    extra, args = _where(budget, occupation)
    base = f"FROM feedback f JOIN users u USING (user_id) WHERE 1=1{extra}"
    conn = connect()
    q = lambda sql: [dict(r) for r in conn.execute(sql, args)]
    out = {
        "features": q(f"SELECT feature, ROUND(AVG(rating),2) avg, COUNT(*) n {base} GROUP BY feature"),
        "distribution": q(f"SELECT feature, rating, COUNT(*) n {base} GROUP BY feature, rating"),
        "by_budget": q(f"SELECT u.budget `group`, feature, ROUND(AVG(rating),2) avg {base} GROUP BY 1, 2"),
        "by_occupation": q(f"SELECT u.occupation `group`, feature, ROUND(AVG(rating),2) avg {base} GROUP BY 1, 2"),
        "by_behavior": q(f"SELECT u.behavior `group`, feature, ROUND(AVG(rating),2) avg {base} GROUP BY 1, 2"),
        "overall": q(f"SELECT ROUND(AVG(rating),2) avg, COUNT(DISTINCT user_id) users {base}")[0],
    }
    conn.close()
    return out


def list_users():
    if not get_experiment():
        return []
    conn = connect()
    rows = [dict(r, interests=json.loads(r["interests"])) for r in conn.execute(
        """SELECT u.user_id, name, age, city, occupation, budget, behavior, interests,
                  ROUND(AVG(rating),1) avg FROM users u JOIN feedback USING (user_id)
           GROUP BY u.user_id ORDER BY u.user_id""")]
    conn.close()
    return rows


def get_user(user_id):
    conn = connect()
    row = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
    if not row:
        conn.close()
        return None
    user = dict(row)
    for key in ("interests", "psychology", "journey", "memory"):
        user[key] = json.loads(user[key])
    user["ratings"] = [dict(r) for r in conn.execute(
        "SELECT feature, rating FROM feedback WHERE user_id=?", (user_id,))]
    conn.close()
    return user
