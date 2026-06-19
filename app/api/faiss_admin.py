from fastapi import APIRouter
import numpy as np

from app.database.database import SessionLocal
from app.database.models import Event

from app.ml.embeddings import engine
from app.ml.faiss_engine import FAISSEngine

router = APIRouter(prefix="/admin", tags=["Admin"])

faiss_engine = FAISSEngine(dim=384)


@router.post("/rebuild-index")
def rebuild_index():

    db = SessionLocal()

    try:

        events = db.query(Event).all()

        if not events:
            return {"message": "No events found"}

        embeddings = []
        items = []

        for event in events:

            vector = engine.embed_event({
                "title": event.title,
                "category": event.category,
                "city": event.city,
                "description": event.description
            })

            embeddings.append(vector)

            items.append({
                "id": event.id,
                "title": event.title,
                "category": event.category,
                "city": event.city,
                "description": event.description
            })

        embeddings = np.array(embeddings)

        faiss_engine.index.reset()

        faiss_engine.add(embeddings, items)

        faiss_engine.save()

        return {
            "message": "FAISS index rebuilt successfully",
            "events_indexed": len(items)
        }

    finally:
        db.close()
