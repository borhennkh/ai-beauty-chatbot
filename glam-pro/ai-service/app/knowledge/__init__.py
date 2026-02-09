"""
Knowledge module for RAG-based app support.

This module provides:
- Vector store for app documentation
- Embedding service for semantic search
- Knowledge retrieval for app support questions
"""

from app.knowledge.vector_store import VectorStore, get_vector_store
from app.knowledge.embedding_service import EmbeddingService, get_embedding_service

__all__ = [
    'VectorStore',
    'get_vector_store',
    'EmbeddingService', 
    'get_embedding_service'
]
