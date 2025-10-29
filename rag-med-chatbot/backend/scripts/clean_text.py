"""
scripts/clean_text.py
---------------------
Cleans raw text extracted from PDFs:
- Removes headers/footers, committee member lists, publishing metadata
- Fixes broken lines & hyphenations
- Normalizes math/markdown artifacts (e.g., $90 mm Hg$, **bold**, \ge)
- Produces cleaned text + metadata for debugging
"""

import re
from pathlib import Path
import json

RAW_DIR = Path("data/raw_extracted")
PROC_DIR = Path("data/processed")
PROC_DIR.mkdir(parents=True, exist_ok=True)


# -----------------------------
# Utility functions
# -----------------------------
def remove_noise_lines(lines):
    """
    Remove junk lines:
    - Page markers (--- PAGE X ---)
    - Journal formatting (J A C C VOL ... ISSN ...)
    - Publishing metadata (DOI, Elsevier, Permissions)
    - Committee lists (lines dominated by names + degrees)
    """

    cleaned = []

    for line in lines:
        l = line.strip()

        # Skip empty lines early
        if not l:
            continue

        # Page markers
        if l.startswith("--- PAGE"):
            continue

        # Publishing metadata
        if any(x in l for x in ["ISSN", "DOI", "Elsevier", "Permissions", "Reprints@", "COPYRIGHT"]):
            continue

        # Journal formatting (all caps, short words)
        if re.match(r"^[A-Z\s\.\-]{5,}$", l) and len(l.split()) <= 10:
            continue

        # Committee member detection:
        # many lines with "MD", "PhD", "FACC", etc.
        if re.search(r"\b(MD|PhD|DO|FACC|FAHA|MS|RN|PharmD)\b", l):
            if sum(token.isupper() or "," in token for token in l.split()) / max(1, len(l.split())) > 0.4:
                continue

        cleaned.append(l)

    return cleaned


def normalize_text(text: str) -> str:
    """
    Normalize leftover artifacts in the cleaned text:
    - Remove LaTeX math markers ($...$)
    - Replace LaTeX \ge, \le with ≥, ≤
    - Remove markdown bold/italic (**bold**, *italic*)
    - Normalize whitespace
    - Remove leftover URLs
    """

    # 1. Remove LaTeX math markers like $90 mm Hg$
    text = re.sub(r"\$(.*?)\$", r"\1", text)

    # 2. Replace LaTeX ≥, ≤ with unicode equivalents
    text = text.replace(r"\ge", "≥").replace(r"\le", "≤")

    # 3. Remove Markdown bold/italics
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)  # bold
    text = re.sub(r"\*(.*?)\*", r"\1", text)      # italic

    # 4. Remove URLs
    text = re.sub(r"https?://\S+", "", text)

    # 5. Normalize whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text


def fix_hyphenation(text):
    """Merge words broken across lines with hyphens."""
    return re.sub(r"(\w+)-\n(\w+)", r"\1\2", text)


def merge_lines_to_paragraphs(lines):
    """
    Merge consecutive lines into paragraphs:
    - New paragraph starts when we see a blank line
    - Otherwise join lines with spaces
    """
    paragraphs = []
    buffer = []

    for line in lines:
        if not line.strip():
            if buffer:
                paragraphs.append(" ".join(buffer).strip())
                buffer = []
        else:
            buffer.append(line.strip())

    if buffer:
        paragraphs.append(" ".join(buffer).strip())

    return paragraphs


def clean_text_file(raw_path: Path, out_txt: Path, out_meta: Path):
    """
    Clean one raw text file into processed text + metadata.
    """

    # Load raw text
    with raw_path.open("r", encoding="utf-8") as f:
        raw = f.read()

    # Split lines
    lines = raw.splitlines()

    # Step 1: remove noise
    lines = remove_noise_lines(lines)

    # Step 2: fix hyphenations
    text = "\n".join(lines)
    text = fix_hyphenation(text)

    # Step 3: merge into paragraphs
    lines = text.splitlines()
    paragraphs = merge_lines_to_paragraphs(lines)

    # Step 4: normalize artifacts inside paragraphs
    paragraphs = [normalize_text(p) for p in paragraphs if p.strip()]

    # Save cleaned text
    with out_txt.open("w", encoding="utf-8") as f:
        f.write("\n\n".join(paragraphs))

    # Save metadata
    meta = {
        "file": raw_path.name,
        "paragraph_count": len(paragraphs),
        "avg_paragraph_length": sum(len(p.split()) for p in paragraphs) / max(1, len(paragraphs)),
        "min_paragraph_length": min((len(p.split()) for p in paragraphs), default=0),
        "max_paragraph_length": max((len(p.split()) for p in paragraphs), default=0),
    }

    with out_meta.open("w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    # Debug preview
    print(f"[CLEANED] {raw_path.name}: {meta['paragraph_count']} paragraphs")
    print("First 3 paragraphs:\n")
    for p in paragraphs[:3]:
        print(">>", p[:200], "...\n")


def run_cleaning():
    for raw_path in RAW_DIR.glob("*.txt"):
        out_txt = PROC_DIR / (raw_path.stem + "_cleaned.txt")
        out_meta = PROC_DIR / (raw_path.stem + "_cleaned.meta.json")
        clean_text_file(raw_path, out_txt, out_meta)


if __name__ == "__main__":
    run_cleaning()
