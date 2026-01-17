import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum

from routers import agent, dossier, runs  # add auth if/when you need it
from routers.metrics import router as metrics_router
from utils.logger import configure_json_logging
from routers import insights
from routers import rag


# --- Logging ---
configure_json_logging()
logger = logging.getLogger("autotrial")
logger.setLevel(logging.INFO)

app = FastAPI(title="AutoTrial.AI Backend", version="0.1.0")

# --- Public config (handy for the frontend / debugging) ---
@app.get("/config")
def config():
    return {
        "LOCAL_MODE": os.getenv("LOCAL_MODE", "false"),
        "ENABLE_BEDROCK": os.getenv("ENABLE_BEDROCK", "false"),
        "ENABLE_S3": os.getenv("ENABLE_S3", "false"),
        "S3_BUCKET": os.getenv("S3_BUCKET", "autotrial-ai-artifacts"),
        "AWS_REGION": os.getenv("AWS_REGION", "us-east-1"),
    }

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ALLOW_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Routers ---
app.include_router(agent.router, prefix="/agent", tags=["agent"])
app.include_router(dossier.router, prefix="/dossier", tags=["dossier"])
app.include_router(runs.router, prefix="/runs", tags=["runs"])
app.include_router(metrics_router, prefix="", tags=["metrics"])  # mounts /metrics
app.include_router(insights.router, tags=["insights"])
app.include_router(rag.router, tags=["rag"])

# --- Health ---
@app.get("/health")
def health():
    return {
        "ok": True,
        "service": "autotrial-ai",
        "region": os.getenv("AWS_REGION", "us-east-1"),
    }

# --- AWS Lambda adapter (if deploying behind API Gateway) ---
handler = Mangum(app)
