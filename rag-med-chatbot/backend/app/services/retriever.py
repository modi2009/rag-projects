"""
retriever.py
------------
Provides functions to query the FAISS vector database.
- Loads FAISS index + metadata at startup
- Encodes user queries with the same embedding model
- Returns top-k most similar text chunks
"""

from pathlib import Path
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# =========================
# CONFIG
# =========================
DB_DIR = Path("D:/PortfolioProject/rag-med-chatbot/backend/data/vector_db")
EMBED_MODEL = "all-mpnet-base-v2"
TOP_K = 3  # number of chunks to retrieve per query

# =========================
# Load model & database
# =========================
print("[Retriever] Loading embedding model...")
print(f"[File] {DB_DIR}")
embed_model = SentenceTransformer(EMBED_MODEL)

# Load all FAISS indexes + metadata
indexes = {}     # filename -> faiss.IndexFlatL2
metadatas = {}   # filename -> {i: chunk_dict}

for faiss_file in DB_DIR.glob("*.faiss"):
    print(f"[Retriever] Loading {faiss_file.name}...")
    index = faiss.read_index(str(faiss_file))
    meta_file = faiss_file.with_suffix(".meta.json")
    with open(meta_file, "r", encoding="utf-8") as f:
        metadata = json.load(f)
    indexes[faiss_file.stem] = index
    metadatas[faiss_file.stem] = metadata

print(f"[Retriever] Loaded {len(indexes)} FAISS indexes.")


# =========================
# Retriever function
# =========================
def retrieve(query: str, top_k: int = TOP_K, db_name: str = None) -> list:
    """
    Retrieve top-k similar chunks for a query.

    Args:
        query (str): user input
        top_k (int): how many chunks to return
        db_name (str): which FAISS db to use (None = first available)

    Returns:
        List[str]: top-k retrieved text chunks
    """
    if not indexes:
        raise RuntimeError("No FAISS indexes loaded.")

    # Pick first DB if not specified
    if db_name is None:
        db_name = list(indexes.keys())[0]

    index = indexes[db_name]
    metadata = metadatas[db_name]

    # Encode query
    query_vec = embed_model.encode([query], convert_to_numpy=True)

    # Search FAISS
    distances, indices = index.search(query_vec, top_k)

    # Collect top chunks
    results = []
    for idx in indices[0]:
        results.append(metadata[str(idx)]["text"])

    return results
