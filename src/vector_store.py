import os
import numpy as np
import chromadb
from typing import List, Any


class VectorStore:
    """ Manages document embeddins in a ChromaDB Vector store"""

    def __init__(self,collection_name:str="all_split_documents",persist_directory: str="data/vector_store"):
        # CHANGED: default path is relative to the project root (the notebook sat one folder deeper: ../data)
        """ 
            Initialize vector store
            Args:
                collection_name:Name of the ChromaDB collection
                persist_directory:Directory to persist the vector store
        """
        self.collection_name=collection_name
        self.persist_directory=persist_directory
        self.client=None
        self.collection=None
        self._initialize_store()

    # CHANGED: collection metadata now sets the distance metric to COSINE.
    # ChromaDB's default is squared-L2, so `1 - distance` (used in RAGRetriever) gave NEGATIVE
    # scores and every chunk got dropped by score_threshold -> "Retrieved 0 documents".
    @staticmethod
    def _collection_metadata():
        return {"description":"PDF embeddings for RAG","hnsw:space":"cosine"}

    def _initialize_store(self):
        """ Initialize ChromaDB client and collection"""
        try:
            # create persistent ChromaDB client
            os.makedirs(self.persist_directory,exist_ok=True)
            self.client=chromadb.PersistentClient(path=self.persist_directory)

            # Get or create collection
            self.collection=self.client.get_or_create_collection(
                name=self.collection_name,
                metadata=self._collection_metadata()  # CHANGED: cosine metric
            )
            print(f"Vector Store initialized, collection:{self.collection_name}")
            print(f"Existing documents in collection:{self.collection.count()}")

            # CHANGED: warn if an OLD collection (created with the default L2 metric) is being reused
            if (self.collection.metadata or {}).get("hnsw:space") != "cosine":
                print("WARNING: this collection was not created with the cosine metric. "
                      "Run the ingestion cell below (it resets the collection) before querying.")

        except Exception as e:
            print(f"Error initializing vector store:{e}")
            raise

    # CHANGED (new method): wipe & recreate the collection with the cosine metric.
    # Needed because (1) the existing collection was built with L2, and (2) the ingestion cell
    # was run twice, so the collection holds 1064 chunks (every chunk duplicated).
    def reset_collection(self):
        """Delete and recreate the collection (cosine metric)"""
        try:
            self.client.delete_collection(self.collection_name)
        except Exception:
            pass  # collection did not exist yet
        self.collection=self.client.get_or_create_collection(
            name=self.collection_name,
            metadata=self._collection_metadata()
        )
        print(f"Collection '{self.collection_name}' reset. Documents now: {self.collection.count()}")
    
    
    def add_documents(self,documents:List[Any],embeddings:np.ndarray):
        """ 
        Add documents and their embedddings to the vector store

        Args:
        documents: List of Langchain doucments
        Embeddings: corresponding embeddings for the documents
        """
        if len(documents)!= len(embeddings):
            raise ValueError("Number of documents must match number of embeddings")
        print(f"Adding {len(documents)} documents to vector store...")


        ids=[]
        metadatas=[]
        documents_text=[]
        embeddings_list=[]


        for i, (doc, embedding) in enumerate(zip(documents, embeddings)):
            # CHANGED: deterministic ID (file + page + chunk index) instead of a random uuid,
            # so re-running ingestion can never create duplicate chunks.
            doc_id = f"{doc.metadata.get('source_file','doc')}_p{doc.metadata.get('page',0)}_c{i}"
            ids.append(doc_id)
            
            # Prepare metadata
            metadata = dict(doc.metadata)
            metadata['doc_index'] = i
            metadata['content_length'] = len(doc.page_content)
            metadatas.append(metadata)
            
            # Document content
            documents_text.append(doc.page_content)
            
            # Embedding
            embeddings_list.append(embedding.tolist())
        
        # Add to collection
        try:
            # CHANGED: upsert instead of add (safe with the deterministic IDs above)
            self.collection.upsert(
                ids=ids,
                embeddings=embeddings_list,
                metadatas=metadatas,
                documents=documents_text
            )
            print(f"Successfully added {len(documents)} documents to vector store")
            print(f"Total documents in collection: {self.collection.count()}")
            
        except Exception as e:
            print(f"Error adding documents to vector store: {e}")
            raise
