import random
import pandas as pd

#4 psychology generation
def generate_psychology():

    profile = {
        "risk_taking": random.choice(['Low', 'Medium', 'High']),
        "price_sensitivity": random.choice(['Low', 'Medium', 'High']),
        "brand_Loyalty": random.choice(['Low', 'Medium', 'High']),
        "technology_adoption": random.choice(['Low', 'Medium', 'High']),
    }

    return profile

