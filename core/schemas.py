from pydantic import BaseModel, Field, ConfigDict
from typing import Any, Optional
from datetime import datetime, timezone
import uuid

AREAS = ["shelter", "food", "transport", "medical", "budget", "shifts"]
class Fact(BaseModel):
    model_config = ConfigDict(extra="ignore")
    field: str
    value: Any = None
    unit: Optional[str] = None
    category: str = "general"
    evidence: str
    confidence: float = Field(default=0.5, ge=0, le=1)
    valid_from: Optional[str] = None
    source_message: str
    status: str = "candidate"

class Constraint(BaseModel):
    field: str
    value: Any = None
    description: str
    evidence: str
    category: str = "general"
    source_message: str

class Extraction(BaseModel):
    message_id: str
    sender: Optional[str] = None
    message_date: Optional[str] = None
    language: str = "unknown"
    relevance: str = "unknown"
    facts: list[Fact] = Field(default_factory=list)
    constraints: list[Constraint] = Field(default_factory=list)
    affected_areas: list[str] = Field(default_factory=list)
    reasoning_summary: str = ""
    raw_output: str = ""

def new_id(prefix="MSG"):
    return f"{prefix}_{uuid.uuid4().hex[:10].upper()}"
def utc_now():
    return datetime.now(timezone.utc).isoformat()
