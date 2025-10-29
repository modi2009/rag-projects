# scripts/run_pipeline.py
"""
Unified pipeline runner for RAG preprocessing:
1. Extract raw text from PDFs
2. Clean the extracted text
3. Chunk and embed into vector DB
4. (Optional) Ingest into API-ready database
"""

from extract_text import process_folder
from clean_text import run_cleaning
from chunk_data import main
from build_vector_db import main as build_vector_db
# If you have an ingest step
# from scripts.ingest import run_ingest


def run_pipeline():
    print("\n[PIPELINE] Step 1: Extract raw text from PDFs")
    process_folder("data/raw_guidelines", "data/raw_extracted")

    print("\n[PIPELINE] Step 2: Clean extracted text")
    run_cleaning()

    print("\n[PIPELINE] Step 3: Chunk + Embed into vector database")
    main()

    print("\n[PIPELINE] Step 4: Build FAISS vector database")
    build_vector_db()

    # Uncomment if you want ingestion as part of the pipeline
    # print("\n[PIPELINE] Step 4: Ingest into API-ready database")
    # run_ingest()

    print("\n✅ Pipeline finished successfully!")


if __name__ == "__main__":
    run_pipeline()
