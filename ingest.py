"""Ingestion pipeline: PDFs -> chunks -> embeddings -> ChromaDB.
Run from the project root:  python ingest.py
(Run it only when you want to (re)build the vector DB.)"""
import numpy as np

from src.data_loader import process_all_pdfs
from src.text_splitter import split_documents
from src.embedding import EmbeddingManager
from src.vector_store import VectorStore
from src.retriever import RAGRetriever

PDF_DIR = "data/raw"   # CHANGED: relative to project root (was ../data/raw in the notebook)


def main():
    ## Read all the pdfs inside the directory
    Processed_documents = process_all_pdfs(PDF_DIR)

    ## Text splitting get into chunks
    all_split_documents = split_documents(Processed_documents)

    embedding_manager = EmbeddingManager()
    vectorstore = VectorStore()

    ### Convert the text to embeddings
    texts = [doc.page_content for doc in all_split_documents]

    ## Generate the Embeddings
    embeddings = embedding_manager.generate_embedding(texts)

    # reset first, so the collection is rebuilt with the cosine metric and ends up with
    # exactly len(all_split_documents) chunks (no duplicates from earlier runs).
    vectorstore.reset_collection()

    ##store int he vector dtaabase
    vectorstore.add_documents(all_split_documents, embeddings)

    # ---- sanity checks for query embedding + retrieval (was a notebook cell) ----
    rag_retriever = RAGRetriever(vectorstore, embedding_manager)

    # 1) the DB holds exactly one vector per chunk (no duplicates)
    n_db, n_chunks = vectorstore.collection.count(), len(all_split_documents)
    print(f"Chunks in DB: {n_db} | chunks created: {n_chunks}")
    assert n_db == n_chunks, "DB count differs from chunk count - re-run the ingestion"

    # 2) query embedding looks right: same dimension as the stored vectors (384 for all-MiniLM-L6-v2)
    test_query = "What are the subjects in III Year I Semester?"
    q_emb = embedding_manager.generate_embedding([test_query])[0]
    print("Query embedding shape:", q_emb.shape, "| L2 norm:", round(float(np.linalg.norm(q_emb)), 3))
    assert q_emb.shape[0] == embeddings.shape[1], "Query/document embedding dimensions differ"

    # 3) retrieval round-trip: searching with a stored chunk's own text must return that chunk (score ~1.0)
    probe = all_split_documents[10].page_content
    top1 = rag_retriever.retrieve(probe, top_k=1)[0]
    print("Self-retrieval similarity:", round(top1['similarity_score'], 4))
    assert top1['content'] == probe and top1['similarity_score'] > 0.99, "Embeddings/DB are out of sync"

    # 4) real query: look at what actually comes back
    for r in rag_retriever.retrieve(test_query, top_k=5):
        m = r['metadata']
        print(f"\n#{r['rank']}  score={r['similarity_score']:.3f}  {m.get('source_file')}  page {m.get('page_label')}")
        print("   ", r['content'][:150].replace("\n", " "), "...")


if __name__ == "__main__":
    main()
