import faiss
import pickle
import numpy as np


class FAISSEngine:
    def __init__(self, dim: int):
        self.index = faiss.IndexFlatIP(dim)
        self.items = []  # event metadata

    def add(self, embeddings: np.ndarray, items: list):
        self.index.add(embeddings.astype("float32"))
        self.items.extend(items)

    def search(self, query_embedding: np.ndarray, k=10):
        query = query_embedding.astype("float32").reshape(1, -1)

        scores, indices = self.index.search(query, k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx != -1:
                results.append({
                    "item": self.items[idx],
                    "score": float(score)
                })

        return results

    def save(self, path="faiss.index"):
        faiss.write_index(self.index, path)

        with open("items.pkl", "wb") as f:
            pickle.dump(self.items, f)

    def load(self, path="faiss.index"):
        self.index = faiss.read_index(path)

        with open("items.pkl", "rb") as f:
            self.items = pickle.load(f)
