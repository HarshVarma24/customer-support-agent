from fastapi import APIRouter, HTTPException
from app.schemas.chat import ChatRequest, ChatResponse, ApprovalRequest, RecoveryRequest
from app.services.agent import generate_response, resume_response, recover_response

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        return generate_response(
            request.message,
            request.thread_id
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Agent failed to process request"
        )


@router.post("/approve", response_model=ChatResponse)
def approve(request: ApprovalRequest):
    try:
        return resume_response(
            request.thread_id,
            request.approved
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to resume workflow"
        )

@router.post("/recover", response_model=ChatResponse)
def recover(request: RecoveryRequest):

    try:
        return recover_response(request.thread_id)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Workflow recovery failed."
        )