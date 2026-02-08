from pydantic import BaseModel
from typing import Optional, Dict, Any

class Product(BaseModel):
    id: Optional[str]
    name: str
    description: Optional[str]
    price: float
    stock: int

class OutboxEvent(BaseModel):
    type: str
    payload: str
    published: bool = False
    attempts: int = 0
    last_attempt: float = 0
    status: Optional[str] = "PENDING"
    error: Optional[str] = None
    trace_headers: Dict[str, str] = {}
