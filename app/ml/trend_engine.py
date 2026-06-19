from collections import defaultdict, Counter
from datetime import datetime, timedelta


class TrendEngine:
    def __init__(self):
        # event_id → list of timestamps
        self.interactions = defaultdict(list)

    def add_interaction(self, user_id: int, event_id: int):
        self.interactions[event_id].append(datetime.utcnow())

    def get_trending(self, top_k=10, days=7):
        cutoff = datetime.utcnow() - timedelta(days=days)

        scores = {}

        for event_id, timestamps in self.interactions.items():
            recent = [t for t in timestamps if t >= cutoff]
            scores[event_id] = len(recent)

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        return ranked[:top_k]
