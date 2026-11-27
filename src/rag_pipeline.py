# Simple RAG pipeline with Gemini

# NEW: same retrieve -> build context -> Gemini flow as before, but returns the answer AND the
# retrieved sources (needed by the API for citations). rag_simple below now just calls this.
def rag_with_sources(query, retriever, llm, top_k=5):

    # Retrieve relevant documents
    results = retriever.retrieve(query, top_k=top_k)

    if not results:
        return {"answer": "No relevant context found to answer the question.", "sources": []}


    context = "\n\n".join(
        [
            f"[Source: {doc['metadata'].get('source_file')}, page {doc['metadata'].get('page_label')}]\n{doc['content']}"
            for doc in results
        ]
    )

    # Generate answer using Gemini
    response = llm.generate_response(
        query=query,
        context=context
    )

    # NEW: one entry per retrieved chunk (the API layer de-duplicates per file/page)
    sources = [
        {
            "source_file": doc['metadata'].get('source_file'),
            "page_label": doc['metadata'].get('page_label'),
            "page_index": doc['metadata'].get('page'),   # 0-based page index from PyPDFLoader
            "similarity_score": doc['similarity_score'],
        }
        for doc in results
    ]

    return {"answer": response, "sources": sources}


def rag_simple(query, retriever, llm, top_k=5):

    # CHANGED: logic moved into rag_with_sources; behaviour of rag_simple is unchanged
    result = rag_with_sources(query, retriever, llm, top_k=top_k)

    # show which pages were used, so retrieval quality is easy to check
    print("\nSources used:")
    for s in result["sources"]:
        print(f"  - {s['source_file']} | page {s['page_label']} | score {s['similarity_score']:.3f}")

    return result["answer"]