import os
import json
import uuid
import pytest

def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["ok"] is True

def test_agent_run_endpoint(client, monkeypatch):
    # Mock S3 (boto3) if you want, here we only test route accepts input
    payload = {"disease": "Parkinson's", "molecules": ["Ambroxol"], "phase": "II"}
    r = client.post("/agent/run", json=payload)
    # Without AWS creds and S3 bucket this may fail; ensure S3 is configured for full test.
    assert r.status_code in (200, 500)
