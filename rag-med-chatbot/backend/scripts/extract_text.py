# scripts/extract_text.py
"""
Step 1: Extract raw text from PDFs.
Usage:
    python scripts/extract_text.py data/raw_guidelines data/raw_extracted
"""
import os
import sys
from pathlib import Path

backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir)

if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)
from app.utils.preprocessing import extract_text_from_pdf, save_text_and_meta




def print_summary_and_preview(stem: str, meta: dict, text: str, preview_chars: int = 500):
    print(f"\n--> Saved: {stem}.txt (meta: {stem}.meta.json)")
    print(f"    Pages: {meta.get('page_count')}")
    for s in meta.get("page_summaries", [])[:3]:
        print(f"      Page {s['page']}: chars={s['chars']}, sample='{s['sample']}'")
    print("\n    Preview of first {} chars:".format(preview_chars))
    print(text[:preview_chars].replace("\n", " ") + ("..." if len(text) > preview_chars else ""))
    print("-" * 80)


def process_folder(input_folder: Path, output_folder: Path):
    input_folder = Path(input_folder)
    output_folder = Path(output_folder)
    output_folder.mkdir(parents=True, exist_ok=True)

    files = list(input_folder.rglob("*.pdf"))
    if not files:
        print("No .pdf files found in", input_folder)
        return

    for f in files:
        print(f"\nProcessing: {f}")
        stem = f.stem
        try:
            result = extract_text_from_pdf(f)
            save_text_and_meta(result["text"], result["meta"], output_folder, stem)
            print_summary_and_preview(stem, result["meta"], result["text"])
        except Exception as e:
            print(f"  ERROR processing {f}: {e}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python scripts/extract_text.py <input_folder> <output_folder>")
        sys.exit(1)
    in_folder = Path(sys.argv[1])
    out_folder = Path(sys.argv[2])
    process_folder(in_folder, out_folder)
