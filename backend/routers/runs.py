# /runs endpoints (list/query)
# /runs endpoints (list/query)
import logging
from fastapi import APIRouter, Query
from typing import List, Dict, Any

from utils.s3_utils import list_prefix, get_json_artifact, exists, presign_if_possible

router = APIRouter()
logger = logging.getLogger("autotrial.runs")

@router.get("/")
def list_runs(user_id: str = "demo", limit: int = Query(20, ge=1, le=100)) -> List[Dict[str, Any]]:
    prefix = f"runs/{user_id}/"
    objects = list_prefix(prefix)

    summaries: List[Dict[str, Any]] = []
    for o in objects:
        if o.endswith("/summary.json"):
            data = get_json_artifact(o)
            if not data:
                continue
            run_id = data.get("run_id")
            dossier_key = f"artifacts/{run_id}/dossier.html"
            has_dossier = exists(dossier_key)
            url = presign_if_possible(dossier_key) if has_dossier else None
            summaries.append({
                **data,
                "has_dossier": has_dossier,
                "dossier_url": url,
            })

    summaries = sorted(summaries, key=lambda x: x.get("start_ts", 0), reverse=True)
    return summaries[:limit]
