
import logging
import uuid

from fastapi import APIRouter, HTTPException, Request

from app.schemas.chat import ChatRequest, ChatResponse
from google.genai import types

logger = logging.getLogger("jntuh.chat")

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, request: Request):

    runner = request.app.state.agent_runner
    session_service = request.app.state.session_service

    # Temporary session per request for the first milestone.
    # We'll add persistent conversation IDs in the next milestone.
    user_id = "web-user"
    session_id = str(uuid.uuid4())

    try:
        session = await session_service.create_session(
            app_name="jntuh_assistant",
            user_id=user_id,
            session_id=session_id
        )

        message = types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=payload.question)
            ]
        )

        answer = ""

        async for event in runner.run_async(
            user_id=user_id,
            session_id=session.id,
            new_message=message
        ):
            if event.is_final_response() and event.content:
                answer = "".join(
                    part.text
                    for part in event.content.parts or []
                    if part.text
                )

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="The agent did not generate a response."
            )

        return ChatResponse(
            answer=answer,
            sources=[]
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Agent execution failed")
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing your question."
        )
