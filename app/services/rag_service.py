"""Wraps the EXISTING RAG system (src/*) for the API.

The heavy objects (embedding model, ChromaDB client, Gemini client) are created ONCE at
application startup and reused for every request.
Names are kept from the notebook: embedding_manager, vectorstore, rag_retriever, gemini_llm.
"""
import logging
from typing import Dict, List, Tuple

from app.core.config import settings
from src.embedding import EmbeddingManager
from src.vector_store import VectorStore
from src.retriever import RAGRetriever
from src.llm import GeminiLLM
from src.rag_pipeline import rag_with_sources

logger = logging.getLogger("jntuh.rag")


class LLMGenerationError(Exception):
    """Gemini call failed (GeminiLLM returns the error text instead of raising)."""


class RAGService:
    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not set. Add it to backend/.env")

        self.embedding_manager = EmbeddingManager()
        self.vectorstore = VectorStore(persist_directory=str(settings.VECTOR_STORE_DIR))
        self.rag_retriever = RAGRetriever(self.vectorstore, self.embedding_manager)
        self.gemini_llm = GeminiLLM(api_key=settings.GEMINI_API_KEY)

        if self.document_count == 0:
            logger.warning("Vector store is EMPTY - run `python ingest.py` from the backend folder first.")

    @property
    def document_count(self) -> int:
        return self.vectorstore.collection.count()

    def ask(self, question: str, top_k: int = 5) -> Tuple[str, List[Dict]]:
        """Run the existing RAG flow; returns (answer, de-duplicated sources)."""
        result = rag_with_sources(question, self.rag_retriever, self.gemini_llm, top_k=top_k)
        answer = result["answer"]

        if answer.startswith("Error generating response"):
            raise LLMGenerationError(answer)

        return answer, self._format_sources(result["sources"])

    @staticmethod
    def _format_sources(raw_sources: List[Dict]) -> List[Dict]:
        """One entry per (file, page), keeping the best score; best match first."""
        best: Dict[Tuple[str, int | None], Dict] = {}
        for s in raw_sources:
            # page_label is the printed page number; fall back to index + 1
            label = str(s.get("page_label") or "")
            if label.isdigit():
                page = int(label)
            elif s.get("page_index") is not None:
                page = int(s["page_index"]) + 1
            else:
                page = None

            key = (s["source_file"], page)
            if key not in best or s["similarity_score"] > best[key]["similarity_score"]:
                best[key] = {
                    "source_file": s["source_file"] or "Unknown document",
                    "page": page,
                    "similarity_score": round(float(s["similarity_score"]), 4),
                }
        return sorted(best.values(), key=lambda x: x["similarity_score"], reverse=True)
