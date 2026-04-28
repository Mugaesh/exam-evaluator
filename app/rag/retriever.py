"""
Logic for rubric ingestion and top-k retrieval using Embedder and VectorStore.
"""
import uuid
from typing import List, Dict, Any
from app.rag.embedder import CodeBERTEmbedder
from app.rag.vector_store import VectorStore

class RAGRetriever:
    """High-level class for ingesting rubrics and retrieving context."""
    
    def __init__(self, collection_name: str = "exam_rubrics"):
        self.embedder = CodeBERTEmbedder()
        self.vector_store = VectorStore()
        self.collection_name = collection_name

    def ingest_rubric(self, exam_id: str, criteria: List[str]) -> None:
        """
        Embed and store rubric criteria for a given exam.
        """
        if not criteria:
            return
            
        embeddings = self.embedder.generate_embeddings(criteria)
        ids = [f"{exam_id}_{uuid.uuid4()}" for _ in criteria]
        metadatas = [{"exam_id": exam_id, "type": "rubric"} for _ in criteria]
        
        self.vector_store.add_documents(
            collection_name=self.collection_name,
            ids=ids,
            embeddings=embeddings,
            documents=criteria,
            metadatas=metadatas
        )

    def get_context(self, exam_id: str, query: str, top_k: int = 3) -> List[str]:
        """
        Retrieve top-k relevant rubric criteria based on the input query (e.g., student code).
        """
        query_embedding = self.embedder.generate_embeddings([query])[0]
        
        results = self.vector_store.search(
            collection_name=self.collection_name,
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        documents = []
        if results and "documents" in results and results["documents"]:
            # Flatten the list of lists
            documents = results["documents"][0]
            
        return documents
