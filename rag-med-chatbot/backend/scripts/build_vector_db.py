"""
build_vector_db.py
------------------
Step 4 of preprocessing:
- Load chunked JSONL files
- Generate embeddings for each chunk
- Store them in a FAISS vector database
"""

import json
from pathlib import Path
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# =========================
# CONFIGURATION
# =========================
INPUT_DIR = Path("data/processed")         # where *_chunks.jsonl live
DB_DIR = Path("data/vector_db")            # where to save FAISS DB
DB_DIR.mkdir(parents=True, exist_ok=True)

EMBED_MODEL = "all-mpnet-base-v2"  # lightweight, fast


def load_chunks(file_path: Path) -> list:
    """
    Load chunks from a JSONL file.
    Returns list of dicts.
    """
    chunks = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            chunks.append(json.loads(line))
    return chunks


def build_embeddings(chunks: list, model) -> np.ndarray:
    """
    Compute embeddings for all chunk texts.
    Returns numpy array of shape (num_chunks, dim).
    """
    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
    return embeddings


def save_faiss_index(embeddings: np.ndarray, chunks: list, output_path: Path):
    """
    Save embeddings + metadata into FAISS.
    We save FAISS index and separate metadata.json file.
    """
    dim = embeddings.shape[1]

    # Build FAISS index (L2 similarity by default)
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    # Save index
    faiss.write_index(index, str(output_path.with_suffix(".faiss")))

    # Save metadata
    metadata = {i: chunk for i, chunk in enumerate(chunks)}
    with open(output_path.with_suffix(".meta.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)


def process_file(file_path: Path, model):
    """
    Process one chunked file:
    - Load chunks
    - Embed
    - Save to FAISS + metadata
    """
    print(f"Processing {file_path.name}...")
    chunks = load_chunks(file_path)
    embeddings = build_embeddings(chunks, model)

    output_path = DB_DIR / file_path.stem
    save_faiss_index(embeddings, chunks, output_path)

    print(f" ✅ Saved {len(chunks)} chunks to {output_path}.faiss")


def main():
    """
    Main entry: process all *_chunks.jsonl files.
    """
    model = SentenceTransformer(EMBED_MODEL)
    for file in INPUT_DIR.glob("*_chunks.jsonl"):
        process_file(file, model)


if __name__ == "__main__":
    main()
