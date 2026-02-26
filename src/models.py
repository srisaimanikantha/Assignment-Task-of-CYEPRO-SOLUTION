from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from enum import Enum
import time

class PriorityHint(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    NORMAL = "NORMAL"
    LOW = "LOW"
    AUTO = "AUTO"

class Channel(str, Enum):
    PUSH = "PUSH"
    EMAIL = "EMAIL"
    SMS = "SMS"
    IN_APP = "IN_APP"

class DecisionType(str, Enum):
    NOW = "NOW"
    LATER = "LATER"
    NEVER = "NEVER"

class Event(BaseModel):
    user_id: str
    event_type: str
    message: str
    source: str
    priority_hint: PriorityHint = PriorityHint.NORMAL
    channel: Channel = Channel.PUSH
    dedupe_key: str
    expires_at: Optional[int] = Field(default_factory=lambda: int(time.time()) + 86400)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class Decision(BaseModel):
    event_id: str
    decision: DecisionType
    reason_code: str
    latency_ms: float
    detail: Optional[str] = None
