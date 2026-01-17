# backend/routers/metrics.py
import os
import time
from typing import Dict, Any
from fastapi import APIRouter

router = APIRouter()

START_TS = time.time()

@router.get("/metrics")
def get_metrics() -> Dict[str, Any]:
    """Simple health/metrics/config snapshot for demos."""
    return {
        "uptime_sec": round(time.time() - START_TS, 1),
        "version": "0.1.0",
        "flags": {
            "LOCAL_MODE": os.getenv("LOCAL_MODE", "false").lower(),
            "ENABLE_S3": os.getenv("ENABLE_S3", "false").lower(),
            "ENABLE_BEDROCK": os.getenv("ENABLE_BEDROCK", "false").lower(),
        },
        "env": {
            "AWS_REGION": os.getenv("AWS_REGION", "us-east-1"),
            "S3_BUCKET": os.getenv("S3_BUCKET", "autotrial-ai-artifacts"),
        },
        "status": "ok",
    }
