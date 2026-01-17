from pydantic import BaseModel
from typing import List

class DossierRequest(BaseModel):
    run_id: str
    style: str = "html"  # or "pdf"

class DossierResponse(BaseModel):
    ok: bool
    html_s3: str
