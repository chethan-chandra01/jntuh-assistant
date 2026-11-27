"""Query pipeline: question -> query embedding -> ChromaDB retrieval -> Gemini answer.
Run from the project root (after ingest.py has built the vector DB):  python main.py"""
import os

from src.embedding import EmbeddingManager
from src.vector_store import VectorStore
from src.retriever import RAGRetriever
from src.llm import GeminiLLM
from src.rag_pipeline import rag_simple


def main():
    embedding_manager = EmbeddingManager()
    vectorstore = VectorStore()
    rag_retriever = RAGRetriever(vectorstore, embedding_manager)

    try:
        gemini_llm = GeminiLLM(
            api_key=os.getenv("GEMINI_API_KEY")
        )

        print("Gemini LLM initialized successfully!")

    except ValueError as e:

        print(f"Warning: {e}")
        return   # CHANGED: the notebook continued with gemini_llm=None; in a script there is nothing to run without the LLM

    print("Retriever ready!")

    query = input("Enter your query :")

    answer = rag_simple(
        query,
        rag_retriever,
        gemini_llm,
    )

    print("\nAnswer:\n", answer)

    


if __name__ == "__main__":
    main()
