# recommendation_engine.py
from app.database.database import SessionLocal
from app.database.models import User

from app.ml.embeddings import engine
from app.ml.faiss_engine import FAISSEngine


def get_recommendations(user_id, top_k=10):

    db = SessionLocal()

    try:

        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            return []

        user_vec = engine.embed_user({
            "interests": user.interests,
            "city": user.city
        })

        faiss_engine = FAISSEngine(dim=384)

        faiss_engine.load()

        results = faiss_engine.search(user_vec, top_k)

        return results

    finally:
        db.close()
