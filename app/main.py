"""FastAPI entry point.   Run from the backend/ folder:  uvicorn app.main:app --reload --port 8000"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import chat
from app.services.rag_service import RAGService

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load embedding model + ChromaDB + Gemini client ONCE, not per request
    app.state.rag_service = RAGService()
    yield


app = FastAPI(title=settings.APP_NAME, version=settings.VERSION, lifespan=lifespan)

# Allow the React dev server (and any origin you list in CORS_ORIGINS) to call the API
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
    return {"name": settings.APP_NAME, "tagline": settings.APP_TAGLINE, "version": settings.VERSION, "docs": "/docs"}


@app.get("/health")
def health(request: Request):
    rag_service: RAGService = request.app.state.rag_service
    return {
        "status": "ok",
        "documents_indexed": rag_service.document_count,
        "llm_model": rag_service.gemini_llm.model_name,
    }
