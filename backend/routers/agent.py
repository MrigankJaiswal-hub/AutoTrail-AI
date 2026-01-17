# routers/agent.py
# /agent endpoints (run, status)
# routers/agent.py
# /agent endpoints (run, status, progress)

import os
import uuid
import time
import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, field_validator
from typing import List, Optional
from utils.metrics import incr
from fastapi import Query

from utils.logger import jlog
from utils.s3_utils import put_json_artifact, get_json_artifact

# Optional: only import the real flow if Bedrock is enabled
ENABLE_BEDROCK = os.getenv("ENABLE_BEDROCK", "true").lower() == "true"
LOCAL_MODE = os.getenv("LOCAL_MODE", "false").lower() == "true"

if ENABLE_BEDROCK:
    from utils.bedrock_agent import run_agentic_flow  # type: ignore
else:
    run_agentic_flow = None  # type: ignore

logger = logging.getLogger("autotrial.agent")
router = APIRouter()


class AgentRunIn(BaseModel):
    disease: str
    molecules: List[str]
    phase: Optional[str] = "II"
    user_id: Optional[str] = "demo"

    @field_validator("molecules")
    @classmethod
    def non_empty(cls, v):
        if not v:
            raise ValueError("molecules must be non-empty")
        return v


class AgentRunOut(BaseModel):
    runId: str
    status: str


@router.post("/run", response_model=AgentRunOut)
def start_run(payload: AgentRunIn):
    run_id = str(uuid.uuid4())
    start_ts = int(time.time())

    jlog(logger, "agent_run_start", run_id=run_id, payload=payload.model_dump())

    incr("agent_runs_started")
    try:
        # Local stub for offline dev
        if LOCAL_MODE or not ENABLE_BEDROCK or run_agentic_flow is None:
            result = {"ok": True, "citations": [], "reg_flags": []}
        else:
            result = run_agentic_flow(
                disease=payload.disease,
                molecules=payload.molecules,
                phase=payload.phase or "II",
                run_id=run_id,
                user_id=payload.user_id or "demo",
            )

        user_id = payload.user_id or "demo"

        # Persist top-level summary so /status works
        put_json_artifact(
            f"runs/{user_id}/{run_id}/summary.json",
            {
                "run_id": run_id,
                "disease": payload.disease,
                "molecules": payload.molecules,
                "phase": payload.phase,
                "start_ts": start_ts,
                "status": "completed" if result.get("ok") else "failed",
                "n_citations": len(result.get("citations", [])),
                "reg_flags": result.get("reg_flags", []),
            },
        )

        # Also persist a minimal plan.json so /dossier/build + /agent/progress have data
        minimal_plan = {
            "goal": f"Evaluate {', '.join(payload.molecules)} for {payload.disease} (Phase {payload.phase or 'II'})",
            "steps": [
                {"id": "plan",   "title": "PLAN — Determine subtasks",           "status": "done", "ts": start_ts},
                {"id": "act",    "title": "ACT — Call tools & collect evidence", "status": "done", "ts": start_ts + 2},
                {"id": "refine", "title": "REFINE — Validate & fill gaps",       "status": "done", "ts": start_ts + 4},
                {"id": "output", "title": "OUTPUT — Save artifacts",             "status": "done", "ts": start_ts + 6},
            ],
            "citations": result.get("citations", []),
            "notes": "Local-mode placeholder plan so dossier can be built.",
        }
        put_json_artifact(f"runs/{user_id}/{run_id}/plan.json", minimal_plan)

        return AgentRunOut(runId=run_id, status="started")
    except Exception as e:
        jlog(logger, "agent_run_error", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail=f"Agent run failed: {e}")


@router.get("/status/{run_id}")
def get_status(run_id: str, user_id: str = "demo"):
    # normalize bad/empty values from clients
    if not user_id or user_id in {"undefined", "null"}:
        user_id = "demo"

    path = f"runs/{user_id}/{run_id}/summary.json"
    obj = get_json_artifact(path)
    if not obj:
        raise HTTPException(status_code=404, detail="Run not found")
    return obj


# --- Progress API (lightweight) ---
@router.get("/progress/{run_id}")
def get_progress(run_id: str, user_id: str = Query("demo")):
    """
    Return simple step progress for the agent run.
    Uses plan.json if present; otherwise returns a minimal stub so the UI can render.
    """
    from utils.s3_utils import get_json_artifact

    plan_key = f"runs/{user_id}/{run_id}/plan.json"
    plan = get_json_artifact(plan_key)

    # Prefer explicit steps if your plan contains them
    steps = []
    if isinstance(plan, dict) and isinstance(plan.get("steps"), list):
        for s in plan["steps"]:
            steps.append({
                "id": str(s.get("id", "")) or "step",
                "title": str(s.get("title", "Working…")),
                "status": str(s.get("status", "done" if s.get("ts") else "pending")),
                "ts": s.get("ts"),
            })

    # Fallback: return the canonical 4-phase flow
    if not steps:
        steps = [
            {"id": "plan",   "title": "PLAN — Subtasks & info needs determined",              "status": "done"},
            {"id": "act",    "title": "ACT — Literature, Regulatory (Q KB), Prior Patterns",  "status": "done" if plan else "pending"},
            {"id": "refine", "title": "REFINE — Validate, fill gaps, produce plan & citations","status": "done" if plan else "pending"},
            {"id": "output", "title": "OUTPUT — Save plan.json, citations.json, build dossier","status": "done" if plan else "pending"},
        ]

    return {"run_id": run_id, "user_id": user_id, "steps": steps}