"""
Embedding service for RAG pipeline.
Generates vector embeddings for knowledge chunks using sentence-transformers.

STEP 4 of RAG Pipeline:
- Convert text chunks into numerical embeddings
- Use sentence-transformers/all-MiniLM-L6-v2 model
- Preserve all metadata and text from STEP 3
- Add embedding vector to each chunk
"""

from typing import List, Dict
from sentence_transformers import SentenceTransformer


# Module-level model instance (loaded once per process)
_model = None


def _get_model() -> SentenceTransformer:
    """
    Get or initialize the embedding model (singleton pattern).
    
    The model is loaded once and cached at module level for efficiency.
    
    Returns:
        SentenceTransformer: The embedding model instance
    """
    global _model
    if _model is None:
        _model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    return _model


def embed_chunks(chunks: List[Dict]) -> List[Dict]:
    """
    Generate embeddings for knowledge chunks.
    
    Takes chunks from STEP 3 (chunker) and enriches each with a vector embedding
    while preserving all original text and metadata.
    
    The embedding model (all-MiniLM-L6-v2) produces 384-dimensional vectors
    optimized for semantic similarity search.
    
    Args:
        chunks: List of chunks from chunk_documents(), each with:
                {
                    "text": str,
                    "metadata": {
                        "category": str,
                        "topic": str,
                        "path": str,
                        "chunk_index": int
                    }
                }
    
    Returns:
        List of embedded chunks, each with:
        {
            "embedding": [float, float, ...],  # 384 dims
            "text": str,
            "metadata": {
                "category": str,
                "topic": str,
                "path": str,
                "chunk_index": int
            }
        }
    
    Example:
        >>> from services.knowledge_loader import load_knowledge_documents
        >>> from services.knowledge_chunker import chunk_documents
        >>> docs = load_knowledge_documents()
        >>> chunks = chunk_documents(docs)
        >>> embedded = embed_chunks(chunks)
        >>> len(embedded[0]["embedding"])
        384
        >>> embedded[0]["metadata"]["category"]
        'core'
    """
    if not chunks:
        return []
    
    # Get the model instance
    model = _get_model()
    
    # Extract text from all chunks for batch processing
    texts = [chunk["text"] for chunk in chunks]
    
    # Generate embeddings in batch (more efficient than one-by-one)
    # Returns numpy arrays, convert to lists for JSON compatibility
    embeddings = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    
    # Enrich each chunk with its embedding
    embedded_chunks = []
    for chunk, embedding in zip(chunks, embeddings):
        embedded_chunk = {
            "embedding": embedding.tolist(),  # Convert numpy array to list
            "text": chunk["text"],
            "metadata": chunk["metadata"]
        }
        embedded_chunks.append(embedded_chunk)
    
    return embedded_chunks


def get_embedding_dimension() -> int:
    """
    Get the dimensionality of embeddings produced by the model.
    
    Useful for validation and vector store configuration.
    
    Returns:
        int: Embedding dimension (384 for all-MiniLM-L6-v2)
    """
    model = _get_model()
    return model.get_sentence_embedding_dimension()
