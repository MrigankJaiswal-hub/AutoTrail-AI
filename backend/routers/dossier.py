# /dossier endpoints (build HTML/PDF, serve HTML/PDF, presign)

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from utils.dossier import build_html_dossier, build_pdf_dossier
from utils.s3_utils import (
    put_text_artifact,
    put_binary_artifact,
    get_text_artifact,
    get_binary_artifact,
    get_json_artifact,
    put_json_artifact,
    presign_if_possible,
    exists,
)
from utils.logger import jlog
from utils.metrics import incr  # optional metrics bump

logger = logging.getLogger("autotrial.dossier")
router = APIRouter()


class DossierIn(BaseModel):
    runId: str
    user_id: Optional[str] = "demo"
    style: Optional[str] = "html"  # "html" or "pdf"


# ------------------------------------------------------------------
# BUILD HTML DOSSIER
# ------------------------------------------------------------------
@router.post("/build")
def build_dossier(payload: DossierIn):
    try:
        user_id = payload.user_id or "demo"
        run_id = payload.runId

        # Ensure plan.json exists; synthesize if missing (LOCAL_MODE friendly)
        plan_key = f"runs/{user_id}/{run_id}/plan.json"
        plan = get_json_artifact(plan_key)
        if not plan:
            summary_key = f"runs/{user_id}/{run_id}/summary.json"
            summary = get_json_artifact(summary_key)
            if not summary:
                raise HTTPException(status_code=404, detail="Run not found")

            plan = {
                "goal": f"Evaluate {', '.join(summary.get('molecules', []))} for {summary.get('disease','')} (Phase {summary.get('phase','II')})",
                "steps": [
                    {
                        "id": "init",
                        "title": "Initialized run",
                        "status": "done",
                        "ts": summary.get("start_ts"),
                    }
                ],
                "citations": [],
                "notes": "Synthesized plan from summary.json (no plan.json present).",
            }
            put_json_artifact(plan_key, plan)
            jlog(logger, "dossier_synth_plan", run_id=run_id)

        html = build_html_dossier(run_id=run_id, user_id=user_id)
        key = f"artifacts/{run_id}/dossier.html"
        url = put_text_artifact(key, html)

        incr("dossier_html_builds")

        presigned = presign_if_possible(key)

        jlog(logger, "dossier_built", run_id=run_id, url=url)
        return {
            "ok": True,
            "html_s3": url,
            "presigned_url_html": presigned,
            "style": "html",
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dossier build failed: {e}")


# ------------------------------------------------------------------
# VIEW HTML (IFRAME-FRIENDLY)
# ------------------------------------------------------------------
@router.get("/html/{run_id}", response_class=HTMLResponse)
def view_dossier_html(run_id: str, user_id: str = "demo", build_if_missing: bool = True):
    key = f"artifacts/{run_id}/dossier.html"
    html = get_text_artifact(key)

    if html:
        return HTMLResponse(content=html, media_type="text/html; charset=utf-8")

    if build_if_missing:
        try:
            html = build_html_dossier(run_id=run_id, user_id=user_id)
            put_text_artifact(key, html)
            jlog(logger, "dossier_autobuilt_on_view", run_id=run_id)
            return HTMLResponse(content=html, media_type="text/html; charset=utf-8")
        except Exception as e:
            raise HTTPException(
                status_code=404,
                detail=f"Dossier not available and auto-build failed: {e}",
            )

    raise HTTPException(status_code=404, detail="Dossier not found")


# ------------------------------------------------------------------
# BUILD PDF
# ------------------------------------------------------------------
@router.post("/build-pdf")
def build_dossier_pdf(payload: DossierIn):
    try:
        user_id = payload.user_id or "demo"
        run_id = payload.runId

        pdf_bytes = build_pdf_dossier(run_id=run_id, user_id=user_id)
        key = f"artifacts/{run_id}/dossier.pdf"
        url = put_binary_artifact(key, pdf_bytes, content_type="application/pdf")

        incr("dossier_pdf_builds")

        presigned = presign_if_possible(key)

        jlog(logger, "dossier_pdf_built", run_id=run_id, url=url)
        return {
            "ok": True,
            "pdf_s3": url,
            "presigned_url_pdf": presigned,
            "style": "pdf",
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dossier PDF build failed: {e}")


# ------------------------------------------------------------------
# SERVE PDF (LOCAL_MODE FRIENDLY)
# ------------------------------------------------------------------
@router.get("/pdf/{run_id}")
def get_dossier_pdf(run_id: str):
    key = f"artifacts/{run_id}/dossier.pdf"
    blob = get_binary_artifact(key)
    if blob is None:
        raise HTTPException(
            status_code=404, detail="Dossier PDF not found; build it first"
        )
    return Response(content=blob, media_type="application/pdf")


# ------------------------------------------------------------------
# PRESIGN HTML (AWS ONLY)
# ------------------------------------------------------------------
@router.get("/presign/{run_id}")
def presign_dossier(run_id: str):
    key = f"artifacts/{run_id}/dossier.html"
    if not exists(key):
        raise HTTPException(status_code=404, detail="Dossier not found")

    url = presign_if_possible(key)
    if not url:
        return JSONResponse({"ok": False, "presigned_url": None})

    return {"ok": True, "presigned_url": url}


# ------------------------------------------------------------------
# PREVIEW HTML (AUTO-BUILD FIX ✅)
# ------------------------------------------------------------------
@router.get("/preview/{run_id}", response_class=HTMLResponse)
def preview_dossier(run_id: str, user_id: Optional[str] = "demo"):
    key = f"artifacts/{run_id}/dossier.html"
    html = get_text_artifact(key)

    if not html:
        try:
            html = build_html_dossier(run_id=run_id, user_id=user_id)
            put_text_artifact(key, html)
            jlog(logger, "dossier_autobuilt_on_preview", run_id=run_id)
        except Exception as e:
            raise HTTPException(
                status_code=404,
                detail=f"Dossier HTML not found and auto-build failed: {e}",
            )

    return HTMLResponse(content=html, status_code=200)
