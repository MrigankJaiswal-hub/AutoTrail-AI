# optional: Cognito token validation
import logging
from fastapi import APIRouter, Depends, HTTPException, Header
from typing import Optional
from utils.logger import jlog
from utils.bedrock_client import verify_cognito_jwt  # helper inside client

router = APIRouter()
logger = logging.getLogger("autotrial.auth")

@router.get("/verify")
def verify(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    ok, claims = verify_cognito_jwt(authorization)
    if not ok:
        raise HTTPException(status_code=401, detail="Invalid token")
    jlog(logger, "auth_ok", sub=claims.get("sub"))
    return {"ok": True, "claims": claims}
