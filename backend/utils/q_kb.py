
# backend/utils/q_kb.py
# Tiny local "knowledge base": index a few PDFs into text chunks and search them.
# Works completely offline. You can still use qkb_answer() as a stub.

import os
import re
import json
import logging
from typing import List, Dict
from pdfminer.high_level import extract_text  # type: ignore[import-not-found]

logger = logging.getLogger("autotrial.qkb")

try:
    from pdfminer.high_level import extract_text  # pip install pdfminer.six
    _PDF_OK = True
except Exception:
    _PDF_OK = False

# Store the index under backend/local_s3 so it persists with your other “local S3” artifacts.
LOCAL_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "local_s3"))
os.makedirs(LOCAL_ROOT, exist_ok=True)
INDEX_PATH = os.path.join(LOCAL_ROOT, "qkb_index.json")


def _split_chunks(text: str, size: int = 800) -> List[str]:
    """Very simple fixed-size chunker with whitespace normalization."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    return [text[i : i + size] for i in range(0, len(text), size)]


def index_pdfs(pdf_dir: str) -> int:
    """
    Index all PDFs in pdf_dir -> write JSON index to INDEX_PATH.
    Returns number of chunks indexed.
    """
    if not _PDF_OK:
        logger.warning("pdfminer.six not available; cannot index PDFs.")
        return 0

    if not os.path.isdir(pdf_dir):
        logger.warning("PDF dir %s not found", pdf_dir)
        return 0

    entries: List[Dict] = []
    for name in os.listdir(pdf_dir):
        if not name.lower().endswith(".pdf"):
            continue
        path = os.path.join(pdf_dir, name)
        try:
            txt = extract_text(path) or ""
            chunks = _split_chunks(txt, size=900)
            for chunk in chunks:
                entries.append({"source": name, "text": chunk})
            logger.info("[QKB] Indexed %s (%d new chunks)", name, len(chunks))
        except Exception as e:
            logger.warning("[QKB] Failed to index %s: %s", name, e)

    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False)

    logger.info("[QKB] Wrote index: %s (total chunks=%d)", INDEX_PATH, len(entries))
    return len(entries)


def search(query: str, k: int = 5) -> List[Dict]:
    """
    Super-simple keyword scorer: counts occurrences of each query token in chunk text.
    Returns top-k [{source, text, score}].
    """
    if not os.path.exists(INDEX_PATH):
        return []
    try:
        with open(INDEX_PATH, "r", encoding="utf-8") as f:
            entries = json.load(f)
    except Exception:
        return []

    q = " ".join(query.lower().split())
    if not q:
        return []

    toks = set(q.split())
    scored: List[Dict] = []
    for e in entries:
        t = e.get("text", "").lower()
        score = sum(t.count(tok) for tok in toks)
        if score > 0:
            scored.append({
                "source": e.get("source", "unknown.pdf"),
                "text": e.get("text", ""),
                "score": int(score),
            })
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:k]


def qkb_answer(question: str) -> Dict:
    """
    Backwards-compatible stub that ALSO tries to attach the best local snippet(s).
    You can replace this later with a real Amazon Q KB call.
    """
    hits = search(question, k=3)
    # basic canned line + attach sources for demo realism
    base = "Per 21 CFR Part 312 and ICH-GCP E6(R2), ensure protocol, informed consent, safety reporting."
    cites = ["21 CFR Part 312", "ICH-GCP E6(R2)"]
    for h in hits:
        cites.append(h["source"])

    return {
        "answer": base,
        "citations": cites[:8],
        "snippets": hits,  # [{source, text, score}]
    }
