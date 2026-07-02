from enum import Enum
from typing import Optional
from pydantic import BaseModel


class Record(BaseModel):
    id: str
    owner: str
    deadline: str
    category: str
    notes: str
    version: int
    amount: Optional[float] = None


class Decision(str, Enum):
    ACCEPTED = "ACCEPTED"
    BLOCKED = "BLOCKED"


class ReasonCode(str, Enum):
    OK = "OK"
    MISSING_INPUT = "MISSING_INPUT"
    STALE = "STALE"
    OUTLIER = "OUTLIER"
    INJECTION_BLOCKED = "INJECTION_BLOCKED"
    LOW_CONFIDENCE = "LOW_CONFIDENCE"
    SCHEMA_DRIFT = "SCHEMA_DRIFT"
    SUPERSEDED_VERSION = "SUPERSEDED_VERSION"


class ValidationResult(BaseModel):
    record_id: str
    decision: Decision
    reason_code: ReasonCode
    message: str
    
class WorkerOutput(BaseModel):
    record_id: str
    summary: str
    recommendation: str
    confidence: float
    status: str
    
class VerifierOutput(BaseModel):
    record_id: str
    approved: bool
    reason: str
    checked_fields: list[str]