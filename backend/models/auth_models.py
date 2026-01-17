from pydantic import BaseModel
from typing import Dict, Any

class VerifyResponse(BaseModel):
    ok: bool
    claims: Dict[str, Any]
