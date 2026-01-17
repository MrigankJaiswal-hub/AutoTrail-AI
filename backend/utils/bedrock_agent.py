# backend/utils/bedrock_agent.py
# AgentCore driver (plan → tool → refine)
# Works in LOCAL_MODE without AWS Bedrock

import os
import json
import time
import logging
from typing import Dict, List, Any

from .q_kb import qkb_answer, search as kb_search
from .athena import record_run_metrics, query_athena
from .s3_utils import put_json_artifact
from .ext_literature import search_pubmed_min
from .logger import jlog

logger = logging.getLogger("autotrial.agentcore")

LOCAL_MODE = os.getenv("LOCAL_MODE", "false").lower() == "true"

# ---------------------------------------------------------
# LLM Abstraction
# ---------------------------------------------------------

def _local_llm(prompt: str, expect_json: bool = False):
    """
    Local fallback when Bedrock is unavailable.
    This keeps the pipeline alive for dev/testing.
    """
    logger.warning("Running in LOCAL_MODE — using mock LLM")

    if expect_json:
        return {
            "hypotheses": [
                {
                    "statement": "Candidate molecules may modulate disease pathways.",
                    "support_pmids": []
                }
            ],
            "endpoints": [
                {
                    "name": "Safety and tolerability",
                    "rationale": "Standard early-phase endpoint",
                    "support_pmids": []
                }
            ],
            "trial_arms": [
                {
                    "name": "Treatment arm",
                    "dosage": "TBD",
                    "n": 30,
                    "masking": "Open-label"
                }
            ],
            "reg_flags": [
                "Mock output — regulatory review required"
            ],
            "citations": []
        }

    return (
        "PLAN:\n"
        "- Review existing literature\n"
        "- Identify endpoints\n"
        "- Check regulatory constraints\n"
    )


def invoke_llm(prompt: str, expect_json: bool = False):
    """
    Unified LLM entrypoint.
    Uses Bedrock if available, otherwise local stub.
    """
    if LOCAL_MODE:
        return _local_llm(prompt, expect_json)

    # Lazy import so LOCAL_MODE never requires boto3 / bedrock
    from .bedrock_client import invoke_llm as _bedrock_invoke
    return _bedrock_invoke(prompt, expect_json=expect_json)

# ---------------------------------------------------------
# System prompt
# ---------------------------------------------------------

SYSTEM_PROMPT = """You are AutoTrial.AI, an agent that plans drug-repurposing trials.
You must strictly follow this loop:
1) PLAN
2) ACT
3) REFINE

Return a structured JSON with:
hypotheses, endpoints, trial_arms, reg_flags, citations.
"""

# ---------------------------------------------------------
# Tools
# ---------------------------------------------------------

def _tool_search_literature(disease: str, molecules: List[str]) -> List[Dict[str, Any]]:
    query = f'("{disease}") AND ({" OR ".join(molecules)}) AND (clinical OR trial)'
    return search_pubmed_min(query, top_k=5)


def _tool_qkb_regulatory(question: str):
    return qkb_answer(question)


def _tool_athena_patterns(disease: str) -> Dict[str, Any]:
    if LOCAL_MODE:
        return {"top_endpoints": []}

    sql = f"""
      SELECT endpoint, COUNT(*) as c
      FROM autotrial_runs
      WHERE disease = '{disease.replace("'", "''")}'
      GROUP BY endpoint
      ORDER BY c DESC
      LIMIT 5
    """
    rows = query_athena(sql)
    return {"top_endpoints": rows}


def _kb_context_snippets(disease: str, molecules: List[str], phase: str, k: int = 3) -> str:
    q = " ".join([disease, phase] + molecules)
    hits = kb_search(q, k=k) or []
    if not hits:
        return "None."

    lines = []
    for i, h in enumerate(hits, start=1):
        txt = h.get("text", "")[:600]
        src = h.get("source", "unknown.pdf")
        lines.append(f"[KB{i}] {txt} (source: {src})")
    return "\n".join(lines)

# ---------------------------------------------------------
# Main Agent Flow
# ---------------------------------------------------------

def run_agentic_flow(
    disease: str,
    molecules: List[str],
    phase: str,
    run_id: str,
    user_id: str
) -> Dict[str, Any]:

    start_time = time.time()

    kb_snips = _kb_context_snippets(disease, molecules, phase)

    # 1) PLAN
    plan_prompt = f"""{SYSTEM_PROMPT}

Local KB:
{kb_snips}

Disease: {disease}
Molecules: {molecules}
Phase: {phase}

Return PLAN only.
"""
    jlog(logger, "plan_start", run_id=run_id)
    plan_text = invoke_llm(plan_prompt)

    put_json_artifact(
        f"runs/{user_id}/{run_id}/plan_raw.json",
        {"plan_text": plan_text},
    )

    # 2) ACT
    literature = _tool_search_literature(disease, molecules)
    regulations = _tool_qkb_regulatory(
        f"What regulatory guidance applies to {phase} trials in {disease}?"
    )
    patterns = _tool_athena_patterns(disease)

    # 3) REFINE
    refine_prompt = f"""{SYSTEM_PROMPT}

KB:
{kb_snips}

LITERATURE:
{json.dumps(literature)[:4000]}

REGULATIONS:
{json.dumps(regulations)[:3000]}

PATTERNS:
{json.dumps(patterns)}

Return final JSON.
"""
    jlog(logger, "refine_start", run_id=run_id)
    final_json = invoke_llm(refine_prompt, expect_json=True)

    put_json_artifact(
        f"runs/{user_id}/{run_id}/plan.json",
        final_json,
    )

    record_run_metrics(
        run_id=run_id,
        user_id=user_id,
        disease=disease,
        molecules=molecules,
        n_citations=len(final_json.get("citations", [])),
        duration_sec=int(time.time() - start_time),
        reg_flags=final_json.get("reg_flags", []),
    )

    return {"ok": True, **final_json}
