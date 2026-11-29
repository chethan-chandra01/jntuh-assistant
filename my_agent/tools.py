
from typing import Optional

from app.services.rag_service import RAGService

# FastAPI injects its already-initialized RAG service here.
_rag_service: Optional[RAGService] = None


def configure_rag_service(service: RAGService) -> None:
    global _rag_service
    _rag_service = service


def search_jntuh_documents(query: str) -> dict:
    """
    Search the JNTUH knowledge base for academic and university information.
    Use this for regulations, exams, results, fees, academic schedules,
    and other JNTUH-specific questions.
    """
    if _rag_service is None:
        return {
            "status": "error",
            "message": "JNTUH document search is not initialized."
        }

    try:
        answer, sources = _rag_service.ask(query)

        return {
            "status": "success",
            "answer": answer,
            "sources": sources
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Document search failed: {str(e)}"
        }
