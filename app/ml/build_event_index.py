import numpy as np

from app.database.database import SessionLocal
from app.database.models import Event

from app.ml.embeddings import embed_event
from app.ml.faiss_engine import (
    create_faiss_index,
    save_mapping
)


def build_index():

    db = SessionLocal()

    events = db.query(Event).all()

    embeddings = []
    mapping = {}

    for idx, event in enumerate(events):

        vector = embed_event({
            "title": event.title,
            "category": event.category,
            "city": event.city
        })

        embeddings.append(vector)

        mapping[idx] = event.id

    embeddings = np.array(embeddings)

    create_faiss_index(embeddings)

    save_mapping(mapping)

    print("FAISS Index Created Successfully")

    db.close()


if __name__ == "__main__":
    build_index()
