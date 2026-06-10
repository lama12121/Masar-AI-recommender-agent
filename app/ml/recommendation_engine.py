# recommendation_engine.py

from app.database.database import SessionLocal
from app.database.models import User, Event

from app.ml.embeddings import embed_user

from app.ml.faiss_engine import (
    load_index,
    load_mapping,
    search
)


def get_recommendations(user_id: int, top_k: int = 10):

    db = SessionLocal()

    try:

        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if not user:
            return []

        user_embedding = embed_user({
            "interests": user.interests,
            "city": user.city
        })

        index = load_index()

        mapping = load_mapping()

        scores, indices = search(
            index,
            user_embedding,
            top_k
        )

        recommendations = []

        for score, idx in zip(scores, indices):

            if idx == -1:
                continue

            event_id = mapping[idx]

            event = db.query(Event).filter(
                Event.id == event_id
            ).first()

            if event:

                recommendations.append({
                    "id": event.id,
                    "title": event.title,
                    "category": event.category,
                    "city": event.city,
                    "score": float(score)
                })

        return recommendations

    finally:
        db.close()
