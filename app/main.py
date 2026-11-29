
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import chat
from app.services.rag_service import RAGService

from my_agent.agent import root_agent
from my_agent.tools import configure_rag_service

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Initialize existing RAG system once
    rag_service = RAGService()

    # Make the same RAG instance available to the ADK tool
    configure_rag_service(rag_service)

    # Initialize ADK session storage and runner
    session_service = InMemorySessionService()

    runner = Runner(
        agent=root_agent,
        app_name="jntuh_assistant",
        session_service=session_service
    )

    app.state.rag_service = rag_service
    app.state.session_service = session_service
    app.state.agent_runner = runner

    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)


@app.get("/")
def root():
    return {
        "name": settings.APP_NAME,
        "tagline": settings.APP_TAGLINE,
        "version": settings.VERSION,
        "docs": "/docs"
    }


@app.get("/health")
def health(request):
    rag_service = request.app.state.rag_service

    return {
        "status": "ok",
        "documents_indexed": rag_service.document_count,
        "llm_model": rag_service.gemini_llm.model_name,
        "agent": "jntuh_assistant"
    }
