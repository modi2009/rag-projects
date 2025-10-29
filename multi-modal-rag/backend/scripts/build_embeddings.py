import json
import numpy as np
from tqdm import tqdm
import torch
import faiss
import os
from PIL import Image

from backend.core.encoders.text_encoder import TextEncoder
from backend.core.encoders.image_encoder import ImageEncoder

DATA_PATH = "data/rag_processed_with_images.jsonl"
TEXT_INDEX_PATH = "data/metadata/faiss_text.index"
IMG_INDEX_PATH = "data/metadata/faiss_image.index"
META_PATH = "data/metadata/metadata.json"


def build_faiss_indexes(batch_size=8):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"🧠 Using device: {device}")

    text_encoder = TextEncoder(device)
    image_encoder = ImageEncoder(device)

    # --- Load all records ---
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = [json.loads(line) for line in f if line.strip()]
    print(f"📦 Loaded {len(data)} records")

    # --- Get text embedding dimension ---
    text_dim = int(text_encoder.encode(["example"]).shape[1])

    # --- Find first valid image and get dimension ---
    valid_image_path = None
    for d in data:
        img_path = d.get("image_path")
        if img_path and os.path.exists(img_path):
            try:
                Image.open(img_path).verify()  # quick check
                valid_image_path = img_path
                break
            except Exception:
                continue

    if valid_image_path is None:
        raise ValueError("❌ No valid image found in dataset for dimension check.")

    # Encode only one image to get embedding dimension
    img_emb = image_encoder.encode([valid_image_path])
    img_dim = int(img_emb.shape[1])

    print(f"✅ FAISS indexes initialized (text={text_dim}, image={img_dim})")

    # --- Create FAISS indexes ---
    text_index = faiss.IndexFlatL2(text_dim)
    img_index = faiss.IndexFlatL2(img_dim)

    metadata = []

    # --- Encode and Add ---
    for i in tqdm(range(0, len(data), batch_size), desc="Building FAISS Indexes"):
        batch = data[i:i + batch_size]
        texts = [item["combined_text"] for item in batch]
        imgs = [item["image_path"] for item in batch if os.path.exists(item["image_path"])]

        if not imgs:  # Skip if no valid images in batch
            continue

        try:
            text_emb = text_encoder.encode(texts).astype("float32")
            img_emb = image_encoder.encode(imgs).astype("float32")

            text_index.add(text_emb)
            img_index.add(img_emb)
            metadata.extend(batch)
        except Exception as e:
            print(f"⚠️ Skipping batch {i // batch_size}: {e}")
            continue

    # --- Save ---
    faiss.write_index(text_index, TEXT_INDEX_PATH)
    faiss.write_index(img_index, IMG_INDEX_PATH)
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(f"✅ Saved FAISS indexes and metadata:")
    print(f" - Text index: {TEXT_INDEX_PATH}")
    print(f" - Image index: {IMG_INDEX_PATH}")
    print(f" - Metadata: {META_PATH}")


if __name__ == "__main__":
    build_faiss_indexes()
