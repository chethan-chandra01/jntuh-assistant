import logging

from fastapi import APIRouter, HTTPException, Request

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag_service import LLMGenerationError, RAGService

logger = logging.getLogger("jntuh.chat")

router = APIRouter(prefix="/api", tags=["chat"])


# Plain `def` (not async): retrieval + Gemini calls are blocking, so FastAPI runs them in a
# worker thread and the server stays responsive for other requests.
@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    rag_service: RAGService = request.app.state.rag_service

    try:
        answer, sources = rag_service.ask(payload.question, top_k=payload.top_k)
    except LLMGenerationError:
        # full error is logged for you; the student only sees a friendly message
        logger.exception("Gemini generation failed")
        raise HTTPException(status_code=502, detail="The AI model could not generate an answer right now. Please try again.")
    except Exception:
        logger.exception("Unexpected error while answering")
        raise HTTPException(status_code=500, detail="Something went wrong while processing your question.")

    return ChatResponse(answer=answer, sources=sources)
