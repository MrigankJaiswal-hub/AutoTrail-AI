# backend/utils/s3_utils.py

import os
import json
import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger("autotrial.s3")

LOCAL_MODE = os.getenv("LOCAL_MODE", "false").lower() == "true"
S3_BUCKET = os.getenv("S3_BUCKET", "autotrial-ai-artifacts")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

# Only import boto3 when needed
if not LOCAL_MODE:
    import boto3
    from botocore.exceptions import ClientError
    _s3 = boto3.client("s3", region_name=AWS_REGION)

# Local mock S3 root
LOCAL_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "local_s3")
)
os.makedirs(LOCAL_ROOT, exist_ok=True)


# --------------------------------------------------
# Helpers
# --------------------------------------------------

def _local_path(key: str) -> str:
    path = os.path.join(LOCAL_ROOT, key.replace("/", os.sep))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def _local_path_no_create(key: str) -> str:
    return os.path.join(LOCAL_ROOT, key.replace("/", os.sep))


def s3_url(key: str) -> str:
    return f"s3://{S3_BUCKET}/{key}"


# --------------------------------------------------
# JSON artifacts
# --------------------------------------------------

def put_json_artifact(key: str, payload: Dict[str, Any]) -> str:
    if LOCAL_MODE:
        path = _local_path(key)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        logger.info(f"[local] put {key}")
        return s3_url(key)

    _s3.put_object(
        Bucket=S3_BUCKET,
        Key=key,
        Body=json.dumps(payload).encode("utf-8"),
        ContentType="application/json",
    )
    return s3_url(key)


def get_json_artifact(key: str) -> Optional[Dict[str, Any]]:
    if LOCAL_MODE:
        path = _local_path_no_create(key)
        if not os.path.exists(path):
            return None
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    try:
        obj = _s3.get_object(Bucket=S3_BUCKET, Key=key)
        return json.loads(obj["Body"].read())
    except Exception:
        return None


# --------------------------------------------------
# TEXT artifacts (HTML dossiers)
# --------------------------------------------------

def put_text_artifact(key: str, text: str) -> str:
    if LOCAL_MODE:
        path = _local_path(key)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        logger.info(f"[local] put {key}")
        return s3_url(key)

    _s3.put_object(
        Bucket=S3_BUCKET,
        Key=key,
        Body=text.encode("utf-8"),
        ContentType="text/html; charset=utf-8",
    )
    return s3_url(key)


def get_text_artifact(key: str) -> Optional[str]:
    if LOCAL_MODE:
        path = _local_path_no_create(key)
        if not os.path.exists(path):
            return None
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    try:
        obj = _s3.get_object(Bucket=S3_BUCKET, Key=key)
        return obj["Body"].read().decode("utf-8")
    except Exception:
        return None


# --------------------------------------------------
# BINARY artifacts (PDF dossiers)
# --------------------------------------------------

def put_binary_artifact(
    key: str, data: bytes, content_type: str = "application/octet-stream"
) -> str:
    if LOCAL_MODE:
        path = _local_path(key)
        with open(path, "wb") as f:
            f.write(data)
        logger.info(f"[local] put {key}")
        return s3_url(key)

    _s3.put_object(
        Bucket=S3_BUCKET,
        Key=key,
        Body=data,
        ContentType=content_type,
    )
    return s3_url(key)


def get_binary_artifact(key: str) -> Optional[bytes]:
    if LOCAL_MODE:
        path = _local_path_no_create(key)
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return f.read()

    try:
        obj = _s3.get_object(Bucket=S3_BUCKET, Key=key)
        return obj["Body"].read()
    except Exception:
        return None


# --------------------------------------------------
# Listing & existence
# --------------------------------------------------

def exists(key: str) -> bool:
    if LOCAL_MODE:
        return os.path.exists(_local_path_no_create(key))

    try:
        _s3.head_object(Bucket=S3_BUCKET, Key=key)
        return True
    except Exception:
        return False


def list_prefix(prefix: str) -> List[str]:
    if LOCAL_MODE:
        base = _local_path_no_create(prefix)
        if not os.path.exists(base):
            return []

        keys: List[str] = []
        for root, _, files in os.walk(base):
            for f in files:
                full = os.path.join(root, f)
                keys.append(
                    os.path.relpath(full, LOCAL_ROOT).replace(os.sep, "/")
                )
        return keys

    keys: List[str] = []
    paginator = _s3.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=S3_BUCKET, Prefix=prefix):
        for c in page.get("Contents", []):
            keys.append(c["Key"])
    return keys


def presign_if_possible(key: str, expires_seconds: int = 3600) -> Optional[str]:
    """
    In AWS mode: return a presigned S3 URL if object exists.
    In LOCAL_MODE: return None (frontend uses local dossier routes).
    """
    if LOCAL_MODE:
        return None

    try:
        return _s3.generate_presigned_url(
            ClientMethod="get_object",
            Params={"Bucket": S3_BUCKET, "Key": key},
            ExpiresIn=expires_seconds,
        )
    except Exception:
        return None
