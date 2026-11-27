from langchain_text_splitters import RecursiveCharacterTextSplitter


## Text splitting get into chunks

def split_documents(documents,chunk_size=1000,chunk_overlap=200):
    text_splitter= RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n","\n"," ",""]
    )
    split_docs=text_splitter.split_documents(documents)
    print(f"split {len(documents)} documents into {len(split_docs)} chunks ")

    if split_docs:
        print(f"\nExample chunk:")
        print(f"Content: {split_docs[0].page_content[:200]}.....")
        print(f"Metadata:{split_docs[0].metadata}")

    return split_docs