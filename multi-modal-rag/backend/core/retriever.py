import faiss
import json
import numpy as np
from backend.core.encoders.text_encoder import TextEncoder
from backend.core.encoders.image_encoder import ImageEncoder
from backend.core.rag.fusion import fuse_results


TEXT_INDEX_PATH = "backend/data/faiss_text.index"
IMG_INDEX_PATH = "backend/data/faiss_image.index"
META_PATH = "backend/data/metadata.json"




class MultimodalRetriever:
    def __init__(self, device="cpu"):
        print("🔍 Loading FAISS indexes and metadata...")
        self.text_index = faiss.read_index(TEXT_INDEX_PATH)
        self.img_index = faiss.read_index(IMG_INDEX_PATH)
        with open(META_PATH, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        self.text_encoder = TextEncoder(device)
        self.image_encoder = ImageEncoder(device)

    def search_text(self, query, top_k=5):
        """Search using a text query."""
        query_emb = self.text_encoder.encode([query]).astype("float32")
        distances, indices = self.text_index.search(query_emb, top_k)
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            meta = self.metadata[idx]
            results.append({"meta": meta, "distance": float(dist)})
        return results

    def search_image(self, image_path, top_k=5):
        """Search using an image query."""
        query_emb = self.image_encoder.encode([image_path]).astype("float32")
        distances, indices = self.img_index.search(query_emb, top_k)
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            meta = self.metadata[idx]
            results.append({"meta": meta, "distance": float(dist)})
        return results

    def fused_search(self, text_query=None, image_path=None, top_k=10, text_weight=0.6, image_weight=0.4):
        """
        Perform multimodal retrieval — text + image fusion.
        Returns fused ranked list.
        """
        print("Running fused search...")
        text_results = []
        image_results = []

        if text_query:
            print("→ Searching text index...")
            text_results = self.search_text(text_query, top_k=top_k)

        if image_path:
            print("→ Searching image index...")
            image_results = self.search_image(image_path, top_k=top_k)

        # Fuse using your core/rag/fusion.py
        fused = fuse_results(
            text_results=text_results,
            image_results=image_results,
            top_k=top_k,
            text_weight=text_weight,
            image_weight=image_weight
        )
        return fused

