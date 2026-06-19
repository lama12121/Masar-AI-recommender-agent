import faiss
import numpy as np


class FAISSEventIndex:
    def __init__(self, dim: int):
        # cosine similarity = Inner Product index
        self.index = faiss.IndexFlatIP(dim)
        self.events = []  # نخزن metadata

    def add_events(self, embeddings: np.ndarray, events: list):
        """
        embeddings: shape (n, dim)
        """
        self.index.add(embeddings.astype(np.float32))
        self.events = events

    def search(self, user_embedding: np.ndarray, top_k=10):
        """
        returns top matching events
        """
        user_embedding = user_embedding.astype(np.float32).reshape(1, -1)

        scores, indices = self.index.search(user_embedding, top_k)

        results = []
        for idx, score in zip(indices[0], scores[0]):
            if idx != -1:
                results.append({
                    "event": self.events[idx],
                    "score": float(score)
                })

        return results
