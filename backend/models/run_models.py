from pydantic import BaseModel
from typing import List, Optional

class RunSummary(BaseModel):
    run_id: str
    user_id: str
    disease: str
    molecules: List[str]
    n_citations: int
    duration_sec: int
    reg_flags: List[str]
    start_ts: int
    status: str
