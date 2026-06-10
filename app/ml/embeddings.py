# embeddings.py

from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Union

# -----------------------------
# 1.Model for Embedding
# -----------------------------
# you can change the model later based on accuracy
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

model = SentenceTransformer(MODEL_NAME)


# -----------------------------
# function for cleaning the text
# -----------------------------
def clean_text(text: str) -> str:
    if not text:
        return ""
    return text.strip().lower()


# 3. convert one text into embedding
def embed_text(text: str) -> np.ndarray:
    text = clean_text(text)
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding


# -----------------------------
# 4.convert a list of text into embedding(Batch)
# -----------------------------
def embed_texts(texts: List[str]) -> np.ndarray:
    texts = [clean_text(t) for t in texts]
    embeddings = model.encode(
        texts, convert_to_numpy=True, show_progress_bar=True)
    return np.array(embeddings)


# 5. تطبيع الـ embeddings (مهم للـ similarity)
# -----------------------------
def normalize_embeddings(embeddings: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    return embeddings / (norms + 1e-10)


# compute similarity using (Cosine Similarity)
def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    vec1 = vec1 / (np.linalg.norm(vec1) + 1e-10)
    vec2 = vec2 / (np.linalg.norm(vec2) + 1e-10)
    return float(np.dot(vec1, vec2))


# -----------------------------
# 7. مثال: embedding للـ Events
# -----------------------------
def embed_event(event: dict) -> np.ndarray:
    """
    event example:
    {
        "title": "...",
        "category": "...",
        "city": "..."
    }
    """
    text = f"{event.get('title', '')} {event.get('category', '')} {event.get('city', '')}"
    return embed_text(text)


# -----------------------------
# 8. مثال: embedding للمستخدم
# -----------------------------
def embed_user(user_profile: dict) -> np.ndarray:
    """
    user_profile example:
    {
        "interests": "AI, sports",
        "city": "Jeddah"
    }
    """
    text = f"{user_profile.get('interests', '')} {user_profile.get('city', '')}"
    return embed_text(text)


# -----------------------------
# 9. مقارنة مستخدم مع عدة أحداث
# -----------------------------
def rank_events(user_embedding: np.ndarray, event_embeddings: np.ndarray):
    """
    يرجع ترتيب الأحداث حسب التشابه
    """
    user_embedding = user_embedding / (np.linalg.norm(user_embedding) + 1e-10)
    event_embeddings = normalize_embeddings(event_embeddings)

    scores = np.dot(event_embeddings, user_embedding)

    ranked_indices = np.argsort(-scores)

    return ranked_indices, scores
