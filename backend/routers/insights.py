# backend/routers/insights.py
import os
import csv
import logging
from typing import Dict, Any, List, Tuple
from fastapi import APIRouter, HTTPException

logger = logging.getLogger("autotrial.insights")
router = APIRouter()

# Try pandas first; fallback to csv if unavailable
try:  # pragma: no cover
    import pandas as pd  # type: ignore
    _HAS_PANDAS = True
except Exception:  # pragma: no cover
    pd = None  # type: ignore
    _HAS_PANDAS = False

DATA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "clinical_trials.csv"))

def _read_trials() -> List[Dict[str, Any]]:
    """
    Load trials from CSV. Works with pandas if present, else pure csv module.
    Expected columns (example): phase, disease, molecule, outcome
    """
    if not os.path.exists(DATA_PATH):
        # Provide a tiny demo dataset if file not found
        logger.warning("clinical_trials.csv not found at %s; using demo rows.", DATA_PATH)
        return [
            {"phase": "I", "disease": "Parkinson's", "molecule": "Ambroxol", "outcome": "success"},
            {"phase": "II", "disease": "Parkinson's", "molecule": "Ambroxol", "outcome": "success"},
            {"phase": "II", "disease": "ALS", "molecule": "Riluzole", "outcome": "failure"},
            {"phase": "III", "disease": "Parkinson's", "molecule": "Levodopa", "outcome": "success"},
            {"phase": "III", "disease": "Alzheimer's", "molecule": "Donepezil", "outcome": "success"},
        ]

    if _HAS_PANDAS:
        df = pd.read_csv(DATA_PATH)
        return df.to_dict(orient="records")

    # csv fallback
    rows: List[Dict[str, Any]] = []
    with open(DATA_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({k: (v.strip() if isinstance(v, str) else v) for k, v in r.items()})
    return rows

@router.get("/insights/trials")
def trials_summary():
    """
    Returns:
    - success_by_phase: [{phase, success, total, rate}]
    - top_pairs: [{molecule, disease, count}]
    """
    rows = _read_trials()
    if not rows:
        raise HTTPException(404, "No trials data available")

    # success by phase
    by_phase: Dict[str, Dict[str, int]] = {}
    for r in rows:
        phase = str(r.get("phase", "")).strip() or "NA"
        outcome = (r.get("outcome") or "").lower()
        bucket = by_phase.setdefault(phase, {"success": 0, "total": 0})
        bucket["total"] += 1
        if outcome == "success":
            bucket["success"] += 1
    success_by_phase = [
        {"phase": ph, "success": v["success"], "total": v["total"], "rate": (v["success"] / v["total"]) if v["total"] else 0.0}
        for ph, v in sorted(by_phase.items(), key=lambda x: x[0])
    ]

    # molecule-disease pairs
    pairs: Dict[Tuple[str, str], int] = {}
    for r in rows:
        m = str(r.get("molecule", "")).strip() or "NA"
        d = str(r.get("disease", "")).strip() or "NA"
        pairs[(m, d)] = pairs.get((m, d), 0) + 1

    top_pairs = [
        {"molecule": k[0], "disease": k[1], "count": c}
        for k, c in sorted(pairs.items(), key=lambda kv: kv[1], reverse=True)[:25]
    ]

    return {"success_by_phase": success_by_phase, "top_pairs": top_pairs}
