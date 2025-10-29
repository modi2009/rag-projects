import faiss
import numpy as np
import os
import pickle

class FaissIndexer:
    """
    Handles adding, searching, saving, and loading embeddings in a FAISS index.
    """

    def __init__(self, dim: int, index_path: str = "index/faiss.index", meta_path: str = "index/metadata.pkl"):
        self.dim = dim
        self.index_path = index_path
        self.meta_path = meta_path
        os.makedirs(os.path.dirname(index_path), exist_ok=True)

        self.embeddings = []
        self.metadata = []

        if os.path.exists(index_path) and os.path.exists(meta_path):
            print("[FaissIndexer] Loading existing index and metadata...")
            self.load()
        else:
            print("[FaissIndexer] Creating new FAISS index...")
            self.index = faiss.IndexFlatL2(dim)

    def add(self, embedding: np.ndarray, meta: dict):
        self.index.add(np.array([embedding]).astype("float32"))
        self.embeddings.append(embedding)
        self.metadata.append(meta)

    def search(self, query_embedding: np.ndarray, k: int = 3):
        if self.index.ntotal == 0:
            return []
        distances, indices = self.index.search(np.array([query_embedding]).astype("float32"), k)
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            if idx < len(self.metadata):
                results.append({"meta": self.metadata[idx], "distance": float(dist)})
        return results

    def save(self):
        print("[FaissIndexer] Saving index and metadata...")
        faiss.write_index(self.index, self.index_path)
        with open(self.meta_path, "wb") as f:
            pickle.dump(self.metadata, f)

    def load(self):
        print("[FaissIndexer] Loading FAISS index and metadata from disk...")
        self.index = faiss.read_index(self.index_path)
        with open(self.meta_path, "rb") as f:
            self.metadata = pickle.load(f)
