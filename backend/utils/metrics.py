# backend/utils/metrics.py
import time
from typing import Dict, Any

_METRICS = {
    "agent_runs_started": 0,
    "dossier_html_builds": 0,
    "dossier_pdf_builds": 0,
    "last_agent_run_ts": None,
    "last_dossier_html_ts": None,
    "last_dossier_pdf_ts": None,
}

def incr(key: str) -> None:
    if key in _METRICS:
        _METRICS[key] = (_METRICS.get(key) or 0) + 1
    now = int(time.time())
    if key == "agent_runs_started":
        _METRICS["last_agent_run_ts"] = now
    elif key == "dossier_html_builds":
        _METRICS["last_dossier_html_ts"] = now
    elif key == "dossier_pdf_builds":
        _METRICS["last_dossier_pdf_ts"] = now

def snapshot(extra: Dict[str, Any] | None = None) -> Dict[str, Any]:
    out = dict(_METRICS)
    if extra:
        out.update(extra)
    return out
