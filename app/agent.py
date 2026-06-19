# agent.py

from app.memory import UserMemory
from app.recommender import Recommender

class HawiAgent:

    def __init__(self):

        self.memory = UserMemory()

        self.recommender = Recommender()

    def recommend(self, user, events, k=10):

        history = self.memory.get_history(
            user["user_id"]
        )

        recommendations = self.recommender.recommend(
            user,
            events,
            k
        )

        return recommendations

    def register_click(
        self,
        user_id,
        event_id
    ):

        self.memory.save_interaction(
            user_id,
            event_id,
            "click"
        )
