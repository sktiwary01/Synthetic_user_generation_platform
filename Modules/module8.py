# this module contains the different ways of organising and using the functions
# from previous modules

import random
import pandas as pd
from module1 import generate_persona
from module2 import generate_behavior
from module7 import simulate_journey
from module5 import generate_answer
from module6 import test_features


def persona_agent():
    return generate_persona()

def interview_agent(user):
    user = generate_behavior(user)
    return generate_answer("What do you expect from this product?", user)

def product_testing_agent(user):
    return test_features(user)

def journey_agent(user):
    return simulate_journey(user)

def main_orchestrator():
    user = persona_agent()
    interview = interview_agent(user)
    testing = product_testing_agent(user)
    journey = journey_agent(user)

    return {
        "persona": user,
        "interview": interview,
        "testing": testing,
        "journey": journey
    }

if __name__ == "__main__":
    print(main_orchestrator())