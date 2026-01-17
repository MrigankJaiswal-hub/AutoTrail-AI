#!/usr/bin/env bash
set -euo pipefail

export AWS_REGION=${AWS_REGION:-us-east-1}
export S3_BUCKET=${S3_BUCKET:-autotrial-ai-artifacts}
export BEDROCK_MODEL_ID=${BEDROCK_MODEL_ID:-anthropic.claude-3-sonnet-20240229-v1:0}

# Run FastAPI locally
uvicorn app:app --reload --port 8000
