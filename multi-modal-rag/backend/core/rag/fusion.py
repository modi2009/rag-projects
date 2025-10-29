# core/rag/fusion.py
from typing import List, Dict, Any, Optional
import math

def l2_to_similarity(distance: float) -> float:
    """
    Convert L2 distance to a similarity score in (0,1].
    Small distance -> score close to 1. Handles 0 distance.
    """
    return 1.0 / (1.0 + float(distance))

def normalize_scores(items: List[Dict[str, Any]], score_key: str="score") -> None:
    """In-place min-max normalize scores to [0,1]. If all equal, set to 1."""
    if not items:
        return
    vals = [it[score_key] for it in items]
    mn, mx = min(vals), max(vals)
    if mx == mn:
        for it in items:
            it[score_key] = 1.0
    else:
        for it in items:
            it[score_key] = (it[score_key] - mn) / (mx - mn)

def fuse_results(
    text_results: List[Dict[str, Any]],
    image_results: List[Dict[str, Any]],
    top_k: int = 10,
    text_weight: float = 0.6,
    image_weight: float = 0.4,
    dedupe_on: str = "item_id"
) -> List[Dict[str, Any]]:
    """
    Fuse two ranked result lists produced by FAISS searches.

    Each result is expected to be a dict that includes at least:
      - "meta": the metadata dict (from metadata.json),
      - "distance": the L2 distance (float) or a score numeric.

    Returns a deduped list of merged results sorted by combined_score desc,
    each item includes fields:
      - "meta", "score_text", "score_image", "combined_score"
    """

    # Convert distances -> similarity for both lists
    text_items = []
    for r in text_results:
        dist = r.get("distance", None)
        score = l2_to_similarity(dist) if dist is not None else float(r.get("score", 0.0))
        text_items.append({"meta": r["meta"], "score_text": score})

    img_items = []
    for r in image_results:
        dist = r.get("distance", None)
        score = l2_to_similarity(dist) if dist is not None else float(r.get("score", 0.0))
        img_items.append({"meta": r["meta"], "score_image": score})

    # Normalize separately
    normalize_scores([{**it, "score": it["score_text"]} for it in text_items], score_key="score")  # no-op but keeps contract
    normalize_scores([{**it, "score": it["score_image"]} for it in img_items], score_key="score")

    # Build map by dedupe key (item_id or image_id)
    merged = {}
    def key_of(meta):
        if dedupe_on and dedupe_on in meta:
            return meta[dedupe_on]
        # fallbacks
        return meta.get("image_id") or meta.get("item_id") or meta.get("image_path")

    for it in text_items:
        k = key_of(it["meta"])
        if k not in merged:
            merged[k] = {"meta": it["meta"], "score_text": it["score_text"], "score_image": 0.0}
        else:
            merged[k]["score_text"] = max(merged[k].get("score_text", 0.0), it["score_text"])

    for it in img_items:
        k = key_of(it["meta"])
        if k not in merged:
            merged[k] = {"meta": it["meta"], "score_text": 0.0, "score_image": it["score_image"]}
        else:
            merged[k]["score_image"] = max(merged[k].get("score_image", 0.0), it["score_image"])

    # Compute weighted combined score
    out = []
    for k, v in merged.items():
        s_text = float(v.get("score_text", 0.0))
        s_img = float(v.get("score_image", 0.0))
        combined = text_weight * s_text + image_weight * s_img
        out.append({"meta": v["meta"], "score_text": s_text, "score_image": s_img, "combined_score": combined})

    # Sort and return top_k
    out.sort(key=lambda x: x["combined_score"], reverse=True)
    return out[:top_k]
