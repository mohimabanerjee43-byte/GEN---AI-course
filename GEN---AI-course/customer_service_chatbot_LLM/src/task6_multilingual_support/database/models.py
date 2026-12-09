from dataclasses import dataclass
from typing import Optional

@dataclass
class SessionRecord:
    session_id: str
    customer_id: str
    created_at: str
    last_activity: str
    ended_at: Optional[str] = None
    summary: str = ""

@dataclass
class MessageRecord:
    session_id: str
    role: str
    content: str
    language: Optional[str] = None
    timestamp: Optional[str] = None