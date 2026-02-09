"""
Embedding Service for RAG

Uses sentence-transformers to create embeddings for semantic search.
Falls back to simple keyword matching if embedding model unavailable.
"""

import logging
from typing import List, Optional
import os

logger = logging.getLogger(__name__)

# Global embedding service instance
_embedding_service: Optional['EmbeddingService'] = None


class EmbeddingService:
    """
    Service for creating text embeddings using sentence-transformers.
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize embedding service.
        
        Args:
            model_name: Name of the sentence-transformer model to use
        """
        self.model_name = model_name
        self.model = None
        self._initialized = False
        
    def initialize(self) -> bool:
        """
        Initialize the embedding model.
        
        Returns:
            True if initialization successful, False otherwise
        """
        if self._initialized:
            return True
            
        try:
            from sentence_transformers import SentenceTransformer
            
            logger.info(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            self._initialized = True
            logger.info("✓ Embedding model loaded successfully")
            return True
            
        except ImportError:
            logger.warning("sentence-transformers not installed. Using fallback.")
            return False
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            return False
    
    def embed(self, text: str) -> List[float]:
        """
        Create embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            List of floats representing the embedding
        """
        if not self._initialized:
            self.initialize()
            
        if self.model is None:
            # Fallback: return empty embedding
            logger.warning("No embedding model available")
            return []
            
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Embedding failed: {e}")
            return []
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Create embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embeddings
        """
        if not self._initialized:
            self.initialize()
            
        if self.model is None:
            return [[] for _ in texts]
            
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True)
            return [e.tolist() for e in embeddings]
        except Exception as e:
            logger.error(f"Batch embedding failed: {e}")
            return [[] for _ in texts]


def get_embedding_service() -> EmbeddingService:
    """Get the global embedding service instance."""
    global _embedding_service
    
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
        _embedding_service.initialize()
        
    return _embedding_service
