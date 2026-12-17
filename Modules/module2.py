import random
import pandas as pd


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
    
    return persona


# 2. Behaviour generation
def generate_behavior(persona):

    if persona['occupation'] == 'Student':
       behavior = 'Price conscious'

    elif persona['occupation'] == 'Software Engineer':
        behavior = 'Technology focused'

    elif persona['occupation'] == 'Business Owner':
        behavior = 'Value focussed'

    else:
        behavior = 'Convenience focussed'

    persona['behavior'] = behavior  # adding new key-value pair to the persona dictionary
    return persona  # return updated persona with behavior

user = generate_behavior(generate_persona())
