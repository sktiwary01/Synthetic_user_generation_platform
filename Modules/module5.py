import random
import pandas as pd

# 5. Answer generation based on persona and question
def generate_answer(question, persona):
    if persona['behavior'] == 'Price conscious':
        answer = (
            "I would prefer affordable pricing "
            "and look for discounts and deals."
        )
    elif persona['behavior'] == 'Technology focused':
        answer = (
            "I am interested in the latest technology "
            "and prefer products with advanced features."
        )
    else:
        answer = (
            "I value convenience and efficiency "
            "and prefer products that save time."
        )

    return answer

question = "what do you expect from this product?"