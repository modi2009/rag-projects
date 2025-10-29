# app/utils/preprocessing.py
from pathlib import Path
import fitz  # PyMuPDF
import json
from typing import Dict, Any


def extract_text_from_pdf(pdf_path: Path) -> Dict[str, Any]:
    """
    Extract text from a PDF file using PyMuPDF.
    Returns a dict with "text" (raw extracted text with page separators)
    and "meta" (basic metadata).
    """
    pdf_path = Path(pdf_path)
    doc = fitz.open(str(pdf_path))

    page_texts = []
    page_summaries = []
    for i, page in enumerate(doc):
        text = page.get_text("text") or ""
        page_summaries.append({
            "page": i + 1,
            "chars": len(text),
            "sample": text.strip()[:200].replace("\n", " "),
            "has_image": bool(page.get_images()),
        })
        if page.get_images():
            print(f"  [info] page {i+1} has {len(page.get_images())} images")

        page_texts.append(text.rstrip())

    full_text = "\n\n".join(
        f"--- PAGE {i+1} ---\n\n{t}" for i, t in enumerate(page_texts)
    )

    meta = {
        "source": pdf_path.name,
        "page_count": len(doc),
        "page_summaries": page_summaries,
    }

    doc.close()
    return {"text": full_text, "meta": meta}


def save_text_and_meta(text: str, meta: Dict[str, Any], out_dir: Path, stem: str) -> None:
    """
    Save extracted text and metadata JSON to out_dir with file stem.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    txt_path = out_dir / f"{stem}.txt"
    meta_path = out_dir / f"{stem}.meta.json"

    txt_path.write_text(text, encoding="utf-8")
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
