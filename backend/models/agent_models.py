from pydantic import BaseModel
from typing import List, Optional, Any

class Hypothesis(BaseModel):
    statement: str
    support_pmids: List[str] = []

class Endpoint(BaseModel):
    name: str
    rationale: str
    support_pmids: List[str] = []

class TrialArm(BaseModel):
    name: str
    dosage: str
    n: int
    masking: str

class Citation(BaseModel):
    pmid: str
    url: str

class Plan(BaseModel):
    hypotheses: List[Hypothesis] = []
    endpoints: List[Endpoint] = []
    trial_arms: List[TrialArm] = []
    reg_flags: List[str] = []
    citations: List[Citation] = []
    raw: Optional[Any] = None
