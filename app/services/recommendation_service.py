from app.database.database import SessionLocal
from app.database.models import User, Event

from app.ml.embeddings import embed_user
from app.ml.faiss_engine import load_index, load_mapping, search

# optional trending (إذا عندك)
from app.ml.trend_engine import TrendEngine


class RecommenderService:

    def __init__(self, embedder=None, faiss_engine=None, trend_engine=None):
        self.embedder = embedder
        self.faiss = faiss_engine

        # trending optional (safe design)
        self.trend = trend_engine

        # weights (tunable later)
        self.alpha = 0.75   # semantic
        self.beta = 0.25    # trending

    # -----------------------------
    # USER VECTOR
    # -----------------------------
    def get_user_vector(self, user):
        return embed_user({
            "interests": user.interests,
            "city": user.city
        })

    # -----------------------------
    # MAIN RECOMMENDATION
    # -----------------------------
    def get_recommendations(self, user_id: int, top_k: int = 10):

        db = SessionLocal()

        try:
            # -----------------------------
            # 1. Get user
            # -----------------------------
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return []

            user_vec = self.get_user_vector(user)

            # -----------------------------
            # 2. Load FAISS
            # -----------------------------
            index = load_index()
            mapping = load_mapping()

            scores, indices = search(index, user_vec, top_k * 2)

            # -----------------------------
            # 3. Trending scores (optional)
            # -----------------------------
            trending_dict = {}
            if self.trend:
                trending_dict = dict(self.trend.get_trending(top_k=50))

            # -----------------------------
            # 4. Map events
            # -----------------------------
            event_ids = [mapping[i] for i in indices if i != -1]

            events = db.query(Event).filter(Event.id.in_(event_ids)).all()
            event_map = {e.id: e for e in events}

            # -----------------------------
            # 5. Build final results
            # -----------------------------
            results = []

            for score, idx in zip(scores, indices):

                if idx == -1:
                    continue

                event_id = mapping[idx]
                event = event_map.get(event_id)

                if not event:
                    continue

                # -----------------------------
                # trending boost
                # -----------------------------
                trend_score = trending_dict.get(event_id, 0)
                norm_trend = min(trend_score / 10, 1)

                # -----------------------------
                # hybrid scoring
                # -----------------------------
                final_score = (
                    self.alpha * float(score) +
                    self.beta * norm_trend
                )

                results.append({
                    "id": event.id,
                    "title": event.title,
                    "category": event.category,
                    "city": event.city,
                    "semantic_score": float(score),
                    "trend_score": norm_trend,
                    "score": final_score
                })

            # -----------------------------
            # 6. Sort results
            # -----------------------------
            results.sort(key=lambda x: x["score"], reverse=True)

            return results[:top_k]

        finally:
            db.close()
