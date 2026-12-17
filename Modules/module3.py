import random
import pandas as pd

#3. UserMemory class
class UserMemory:
    
    def __init__(self):
        self.memory = []

    def add_memory(self, question, answer):
        self.memory.append({
            "question": question,
            "answer": answer
        })

    def show_memory(self):
        return self.memory

user_memory = UserMemory()

user_memory.add_memory(
    "shopping budget",
    "2000"
)

user_memory.add_memory(
    "preferred category",
    "Electronics"
)

