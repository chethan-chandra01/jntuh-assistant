
# Import your existing RAG function
from app.rag.pipeline import retrieve_answer


def search_jntuh_documents(query: str) -> dict:
    """
    Search JNTUH documents for academic information.

    Args:
        query: The student's question about JNTUH.

    Returns:
        Retrieved answer from the JNTUH knowledge base.
    """

    try:
        result = retrieve_answer(query)

        return {
            "status": "success",
            "query": query,
            "result": result
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
