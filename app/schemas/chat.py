from typing import Optional, Dict, Any
from pydantic import BaseModel, StrictBool

class ChatRequest(BaseModel):
    message: str
    thread_id: str

class ChatResponse(BaseModel):
    status: str
    thread_id: str
    response: Optional[str] = None
    message: Optional[str] = None
    approval_request: Optional[Dict[str, Any]] = None

class ApprovalRequest(BaseModel):
    thread_id: str
    approved: StrictBool

class RecoveryRequest(BaseModel):
    thread_id: str