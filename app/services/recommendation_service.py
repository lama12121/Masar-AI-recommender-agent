from app.database.database import SessionLocal
from app.database.models import User
from app.database.models import Event


def recommend_events(user_id):

    db = SessionLocal()

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        return []

    interests = user.interests.split(",")

    events = db.query(Event).all()

    recommendations = []

    for event in events:

        score = 0

        if event.category in interests:
            score += 2

        if event.city == user.city:
            score += 1

        recommendations.append({
            "event_id": event.id,
            "title": event.title,
            "score": score
        })

    recommendations.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return recommendations
