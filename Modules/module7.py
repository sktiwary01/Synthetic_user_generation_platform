import random
import pandas as pd
from module2 import generate_persona

def simulate_journey(persona):
    journey = [
          "open Application",
          "search Product",
          "compare_Prices",
          "Add to cart",
          "Checkout",
          "Payment"
    ]

    if persona["budget"] == "Low":
        journey.insert(
            2, "Check Discounts"
        )
    return journey

user = generate_persona()

    