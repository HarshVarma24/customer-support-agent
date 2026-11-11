# pyrefly: ignore[missing-import]
from os import stat
from test_tools import response
# pyrefly: ignore[missing-import]
from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.llm import generate_response

router = APIRouter(prefix="/chat",tags=["Chat"])

@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        answer = generate_response(request.message)
        return ChatResponse(response=answer)
    
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Agent failed to process request"
        )
