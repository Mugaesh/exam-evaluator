"""
Unit tests for RAG components.
"""
from unittest.mock import patch, MagicMock
from app.rag.retriever import RAGRetriever

@patch('app.rag.retriever.VectorStore')
@patch('app.rag.retriever.CodeBERTEmbedder')
def test_rag_ingest(MockEmbedder, MockVectorStore):
    # Setup mocks
    mock_embedder_inst = MockEmbedder.return_value
    mock_embedder_inst.generate_embeddings.return_value = [[0.1, 0.2, 0.3]]
    
    mock_vs_inst = MockVectorStore.return_value
    
    retriever = RAGRetriever()
    retriever.ingest_rubric("exam1", ["Needs input validation"])
    
    # Assert embedding was generated
    mock_embedder_inst.generate_embeddings.assert_called_once_with(["Needs input validation"])
    
    # Assert vector store add_documents was called
    mock_vs_inst.add_documents.assert_called_once()
    
@patch('app.rag.retriever.VectorStore')
@patch('app.rag.retriever.CodeBERTEmbedder')
def test_rag_retrieve(MockEmbedder, MockVectorStore):
    mock_embedder_inst = MockEmbedder.return_value
    mock_embedder_inst.generate_embeddings.return_value = [[0.1, 0.2, 0.3]]
    
    mock_vs_inst = MockVectorStore.return_value
    mock_vs_inst.search.return_value = {"documents": [["Needs input validation"]]}
    
    retriever = RAGRetriever()
    results = retriever.get_context("exam1", "my code snippet")
    
    assert results == ["Needs input validation"]
