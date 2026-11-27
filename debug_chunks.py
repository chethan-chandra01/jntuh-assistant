"""Debug helper: which chunks contain a course, and what does retrieval return for it?
Run from the project root:  python debug_chunks.py"""
from src.data_loader import process_all_pdfs
from src.text_splitter import split_documents
from src.embedding import EmbeddingManager
from src.vector_store import VectorStore
from src.retriever import RAGRetriever

PDF_DIR = "data/raw"


def main():
    all_split_documents = split_documents(process_all_pdfs(PDF_DIR))
    embedding_manager = EmbeddingManager()
    rag_retriever = RAGRetriever(VectorStore(), embedding_manager)

    # which chunks actually contain the course, and do any of them contain the units?
    for i, d in enumerate(all_split_documents):
        t = d.page_content.lower()
        if "computer organization" in t:
            print(i, "page", d.metadata['page_label'], "| has UNIT:", "unit" in t, "|", d.page_content[:80].replace("\n", " "))

    print("max tokens embedded:", embedding_manager.model.max_seq_length)

    for r in rag_retriever.retrieve("Computer Organization and Architecture syllabus units", top_k=10):
        print(r['rank'], round(r['similarity_score'], 3), "page", r['metadata']['page_label'], "|", r['content'][:90].replace("\n", " "))


if __name__ == "__main__":
    main()
