"""
ChromaDB vector store connection and operations.
"""
import os
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings

class VectorStore:
    """Manages connection and operations for ChromaDB."""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        self.client = chromadb.PersistentClient(path=persist_directory)
        
    def get_or_create_collection(self, collection_name: str):
        """Retrieve or create a collection in ChromaDB."""
        return self.client.get_or_create_collection(name=collection_name)

    def add_documents(self, collection_name: str, ids: List[str], embeddings: List[List[float]], documents: List[str], metadatas: Optional[List[Dict[str, Any]]] = None) -> None:
        """Add documents and their embeddings to a collection."""
        collection = self.get_or_create_collection(collection_name)
        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )

    def search(self, collection_name: str, query_embeddings: List[List[float]], n_results: int = 5) -> Dict[str, Any]:
        """Search the vector store for similar documents."""
        collection = self.get_or_create_collection(collection_name)
        results = collection.query(
            query_embeddings=query_embeddings,
            n_results=n_results
        )
        return results
