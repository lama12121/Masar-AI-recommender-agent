from collections import defaultdict
from trend import get_trending_events
from models import User, Event
from database import SessionLocal
from models import Interaction, Event
from collections import Counter


def get_trending_events(limit=3):

    db = SessionLocal()

    interactions = db.query(Interaction).all()

    counter = Counter([i.event_id for i in interactions])

    trending = counter.most_common(limit)

    return [event_id for event_id, count in trending]


def content_based(user, events):
    interests = user.interests.split(",")

    results = []

    for event in events:

        score = 0

        if event.category in interests:
            score += 2

        if event.city == user.city:
            score += 1

        results.append((event.id, score))

    return results


def hybrid_recommend(user_id):

    db = SessionLocal()

    user = db.query(User).filter(User.id == user_id).first()
    events = db.query(Event).all()

    scores = defaultdict(int)

    # 1. Content-Based
    interests = user.interests.split(",")

    for event in events:
        if event.category in interests:
            scores[event.id] += 2

        if event.city == user.city:
            scores[event.id] += 1

    # 2. Trending Boost
    trending = get_trending_events()

    for event_id in trending:
        scores[event_id] += 3

    # 3. Sorting final results
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    return ranked
