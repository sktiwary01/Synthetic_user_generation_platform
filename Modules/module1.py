import random
import pandas as pd

# synthetic user profiles generation
def generate_persona():

    occupations = [
        "Student",
        'Software Engineer',
        'Business Owner',
        'Teacher',
        'Homemaker'
    ]
    interests = [
        "Technology",
        'Shopping',
        "Education",
        "Finance",
        "Healthcare"
    ]

    persona = {
        "name": f"User{random.randint(1, 1000)}",
        "age": random.randint(18, 60),
        "occupation": random.choice(occupations),
        "interest": random.sample(interests, 2),
        "budget": random.choice([
            "Low",
            "Medium",
            "High"
        ])
    }
    
    return persona # return persona
