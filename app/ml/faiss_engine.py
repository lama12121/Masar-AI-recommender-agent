import faiss
import pickle
import numpy as np

INDEX_PATH = "app/data/faiss_index.bin"
MAPPING_PATH = "app/data/event_mapping.pkl"


def save_index(index):
    faiss.write_index(index, INDEX_PATH)


def load_index():
    return faiss.read_index(INDEX_PATH)


def save_mapping(mapping):
    with open(MAPPING_PATH, "wb") as f:
        pickle.dump(mapping, f)


def load_mapping():
    with open(MAPPING_PATH, "rb") as f:
        return pickle.load(f)


def create_faiss_index(embeddings):

    embeddings = embeddings.astype("float32")

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    faiss.normalize_L2(embeddings)

    index.add(embeddings)

    save_index(index)

    return index


def search(index, query_embedding, k=10):

    query_embedding = query_embedding.reshape(1, -1).astype("float32")

    faiss.normalize_L2(query_embedding)

    scores, indices = index.search(query_embedding, k)

    return scores[0], indices[0]
