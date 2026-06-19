# memory.py

import pandas as pd
import os


class UserMemory:

    def __init__(self):

        self.memory_file = "data2/user_memory.csv"

        if os.path.exists(self.memory_file):
            self.memory = pd.read_csv(self.memory_file)

        else:
            self.memory = pd.DataFrame(
                columns=["user_id", "event_id", "action"]
            )

    def save_interaction(self, user_id, event_id, action):

        new_row = pd.DataFrame([{
            "user_id": user_id,
            "event_id": event_id,
            "action": action
        }])

        self.memory = pd.concat(
            [self.memory, new_row],
            ignore_index=True
        )

        self.memory.to_csv(
            self.memory_file,
            index=False
        )

    def get_history(self, user_id):

        return self.memory[
            self.memory["user_id"] == user_id
        ]
