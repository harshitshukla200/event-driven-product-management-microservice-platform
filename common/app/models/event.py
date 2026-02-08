from pydantic import BaseModel
from typing import Any, Dict, Optional

class Event(BaseModel):
    type: str
    payload: str
    published: bool = False
    trace_headers: Optional[Dict[str, str]] = None
