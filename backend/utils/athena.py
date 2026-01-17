# Athena query executor + Glue catalog ops
import os
import time
import json
import logging
import boto3
from typing import Dict, List

logger = logging.getLogger("autotrial.athena")

ATHENA_DB = os.getenv("ATHENA_DB", "autotrial_ai")
ATHENA_OUTPUT = os.getenv("ATHENA_OUTPUT", "s3://autotrial-ai-athena-results/")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

_athena = boto3.client("athena", region_name=AWS_REGION)

def query_athena(sql: str, wait: bool = True) -> List[Dict]:
    logger.info(f"[Athena] {sql}")
    q = _athena.start_query_execution(
        QueryString=sql,
        QueryExecutionContext={"Database": ATHENA_DB},
        ResultConfiguration={"OutputLocation": ATHENA_OUTPUT},
    )
    qid = q["QueryExecutionId"]
    if not wait:
        return [{"execution_id": qid}]
    # Poll (simple)
    while True:
        status = _athena.get_query_execution(QueryExecutionId=qid)["QueryExecution"]["Status"]["State"]
        if status in ("SUCCEEDED", "FAILED", "CANCELLED"):
            break
        time.sleep(0.7)
    if status != "SUCCEEDED":
        logger.warning(f"[Athena] status={status}")
        return []
    res = _athena.get_query_results(QueryExecutionId=qid)
    rows = []
    headers = [c["VarCharValue"] for c in res["ResultSet"]["Rows"][0]["Data"]]
    for r in res["ResultSet"]["Rows"][1:]:
        row = {}
        cells = r["Data"]
        for i, h in enumerate(headers):
            row[h] = (cells[i].get("VarCharValue") if i < len(cells) else None)
        rows.append(row)
    return rows

def record_run_metrics(run_id: str, user_id: str, disease: str, molecules: List[str], n_citations: int, duration_sec: int, reg_flags: List[str]):
    """
    In Athena you usually CTAS/INSERT via an ETL (Glue, Firehose, etc.).
    For a demo, we also persist a metrics JSON to S3 (queriable via Glue).
    """
    from .s3_utils import put_json_artifact
    put_json_artifact(
        f"runs/{user_id}/{run_id}/metrics.json",
        {
            "run_id": run_id,
            "user_id": user_id,
            "disease": disease,
            "molecules": molecules,
            "n_citations": n_citations,
            "duration_sec": duration_sec,
            "reg_flags": reg_flags,
            "ts": int(time.time()),
        },
    )
