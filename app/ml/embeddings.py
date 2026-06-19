from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict


class EmbeddingEngine:

    def __init__(self, model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        self.model = SentenceTransformer(model_name)

    # -----------------------------
    # CLEAN TEXT
    # -----------------------------
    def clean_text(self, text: str) -> str:
        if not text:
            return ""
        return " ".join(text.lower().strip().split())

    # -----------------------------
    # BATCH EMBEDDING
    # -----------------------------

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        texts = [self.clean_text(t) for t in texts]

        return self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

    # -----------------------------
    # SINGLE EMBEDDING
    # -----------------------------
    def embed_text(self, text: str) -> np.ndarray:
        return self.model.encode(
            self.clean_text(text),
            convert_to_numpy=True,
            normalize_embeddings=True
        )

    # -----------------------------
    # EVENT EMBEDDING
    # -----------------------------
    def embed_event(self, event: Dict) -> np.ndarray:
        text = f"""
        TITLE: {event.get('title', '')}
        CATEGORY: {event.get('category', '')}
        CITY: {event.get('city', '')}
        DESCRIPTION: {event.get('description', '')}
        """

        return self.embed_text(text)

    # -----------------------------
    # USER EMBEDDING
    def embed_user(self, user: Dict) -> np.ndarray:
        interests = user.get("interests", [])

        if isinstance(interests, list):
            interests = " ".join(interests)

        text = f"""
        INTERESTS: {interests}
        CITY: {user.get('city', '')}
        """

        return self.embed_text(text)

    # -----------------------------
    # COMMUNITY EMBEDDING
    # -----------------------------
    def embed_community(self, community: Dict) -> np.ndarray:
        text = f"""
        NAME: {community.get('name', '')}
        CATEGORY: {community.get('category', '')}
        DESCRIPTION: {community.get('description', '')}
        """

        return self.embed_text(text)


engine = EmbeddingEngine()
