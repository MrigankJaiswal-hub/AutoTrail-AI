import os
import json
import logging

logger = logging.getLogger("autotrial.storage")

STORAGE_MODE = os.getenv("STORAGE_MODE", "local")  # local | s3

LOCAL_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "local_s3")
)
os.makedirs(LOCAL_ROOT, exist_ok=True)

def put_object(key: str, data: str | bytes):
    """
    Unified storage API.
    """
    if STORAGE_MODE == "s3":
        return _put_s3(key, data)
    return _put_local(key, data)

def _put_local(key: str, data: str | bytes):
    path = os.path.join(LOCAL_ROOT, key)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    mode = "wb" if isinstance(data, bytes) else "w"
    with open(path, mode, encoding=None if mode == "wb" else "utf-8") as f:
        f.write(data)

    logger.info(f"[local-storage] wrote {path}")

def _put_s3(key: str, data: str | bytes):
    import boto3
    s3 = boto3.client("s3")

    bucket = os.getenv("ARTIFACT_BUCKET")
    if not bucket:
        raise RuntimeError("ARTIFACT_BUCKET not set")

    s3.put_object(
        Bucket=bucket,
        Key=key,
        Body=data.encode() if isinstance(data, str) else data,
    )
