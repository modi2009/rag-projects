"""
chunk_data.py
-------------
Step 3 of preprocessing:
- Load cleaned guideline text
- Split it into manageable chunks with overlap
- Save chunks into JSONL format for later embedding
"""

import os
import json
from pathlib import Path

# =========================
# CONFIGURATION
# =========================
INPUT_DIR = Path("data/processed")       # where cleaned txt files are stored
OUTPUT_DIR = Path("data/processed")      # save chunks in the same folder
CHUNK_SIZE = 1000                         # approx number of words per chunk
CHUNK_OVERLAP = 200                       # overlap words between chunks


def load_cleaned_text(file_path: Path) -> str:
    """
    Load the cleaned text file into a single string.
    Each line in the cleaned file represents a paragraph.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def chunk_text(text: str, chunk_size: int, overlap: int) -> list:
    """
    Split text into overlapping chunks.

    Args:
        text (str): the full cleaned document text
        chunk_size (int): target number of words per chunk
        overlap (int): number of words to overlap between chunks

    Returns:
        list of dicts: [{"chunk_id": int, "text": str}, ...]
    """
    words = text.split()
    chunks = []
    start = 0
    chunk_id = 1

    while start < len(words):
        # Take a slice of words
        end = start + chunk_size
        chunk_words = words[start:end]

        # Join back to string
        chunk_text = " ".join(chunk_words)

        # Add to list
        chunks.append({"chunk_id": chunk_id, "text": chunk_text})
        chunk_id += 1

        # Move forward but keep some overlap
        start = end - overlap

        # Safety: break if infinite loop
        if start <= 0:
            break

    return chunks


def save_chunks(chunks: list, output_path: Path):
    """
    Save chunks into JSONL format.
    Each line is a JSON object with chunk_id and text.
    """
    with open(output_path, "w", encoding="utf-8") as f:
        for chunk in chunks:
            json.dump(chunk, f, ensure_ascii=False)
            f.write("\n")


def process_file(file_path: Path):
    """
    Process a single cleaned .txt file:
    - Load text
    - Chunk it
    - Save to JSONL
    - Print stats for debugging
    """
    print(f"Processing {file_path.name}...")

    # Load
    text = load_cleaned_text(file_path)

    # Chunk
    chunks = chunk_text(text, CHUNK_SIZE, CHUNK_OVERLAP)

    # Save
    output_path = OUTPUT_DIR / f"{file_path.stem}_chunks.jsonl"
    save_chunks(chunks, output_path)

    # Debug info
    print(f" ✅ Created {len(chunks)} chunks")
    avg_len = sum(len(c['text'].split()) for c in chunks) / len(chunks)
    print(f"    Avg chunk length: {avg_len:.1f} words")

    # Preview first 2 chunks
    for c in chunks[:2]:
        print(f"--- Chunk {c['chunk_id']} ---")
        print(c['text'][:300], "...\n")


def main():
    """
    Main entry: process all *_cleaned.txt files.
    """
    for file in INPUT_DIR.glob("*_cleaned.txt"):
        process_file(file)


if __name__ == "__main__":
    main()
