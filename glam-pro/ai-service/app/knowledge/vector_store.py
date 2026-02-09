"""
Vector Store for RAG using ChromaDB

Stores and retrieves app support knowledge documents.
"""

import logging
import os
from typing import List, Dict, Optional, Any
from pathlib import Path

logger = logging.getLogger(__name__)

# Global vector store instance
_vector_store: Optional['VectorStore'] = None


class VectorStore:
    """
    ChromaDB-based vector store for app support documentation.
    """
    
    def __init__(self, persist_directory: str = None):
        """
        Initialize vector store.
        
        Args:
            persist_directory: Directory to persist ChromaDB data
        """
        if persist_directory is None:
            base_dir = Path(__file__).resolve().parent.parent.parent
            persist_directory = str(base_dir / "chroma_db")
            
        self.persist_directory = persist_directory
        self.collection_name = "app_support_docs"
        self.client = None
        self.collection = None
        self._initialized = False
        
    def initialize(self) -> bool:
        """
        Initialize ChromaDB client and collection.
        
        Returns:
            True if initialization successful
        """
        if self._initialized:
            return True
            
        try:
            import chromadb
            from chromadb.config import Settings
            
            # Create persist directory if needed
            os.makedirs(self.persist_directory, exist_ok=True)
            
            logger.info(f"Initializing ChromaDB at: {self.persist_directory}")
            
            # Initialize client with persistence
            self.client = chromadb.Client(Settings(
                chroma_db_impl="duckdb+parquet",
                persist_directory=self.persist_directory,
                anonymized_telemetry=False
            ))
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Glam Pro app support documentation"}
            )
            
            self._initialized = True
            doc_count = self.collection.count()
            logger.info(f"✓ Vector store initialized: {doc_count} documents")
            
            return True
            
        except ImportError:
            logger.error("chromadb not installed. Run: pip install chromadb")
            return False
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
            return False
    
    def add_documents(self, documents: List[Dict[str, Any]]) -> bool:
        """
        Add documents to the vector store.
        
        Args:
            documents: List of dicts with 'id', 'content', 'metadata'
            
        Returns:
            True if successful
        """
        if not self._initialized:
            if not self.initialize():
                return False
        
        try:
            from app.knowledge.embedding_service import get_embedding_service
            embedding_service = get_embedding_service()
            
            ids = []
            contents = []
            metadatas = []
            embeddings = []
            
            for doc in documents:
                ids.append(doc['id'])
                contents.append(doc['content'])
                metadatas.append(doc.get('metadata', {}))
                
            # Create embeddings
            embeddings = embedding_service.embed_batch(contents)
            
            # Add to collection
            if embeddings and embeddings[0]:  # If embeddings available
                self.collection.add(
                    ids=ids,
                    documents=contents,
                    metadatas=metadatas,
                    embeddings=embeddings
                )
            else:
                # Add without embeddings (ChromaDB will use default)
                self.collection.add(
                    ids=ids,
                    documents=contents,
                    metadatas=metadatas
                )
            
            logger.info(f"Added {len(documents)} documents to vector store")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            return False
    
    def search(self, query: str, n_results: int = 3) -> List[Dict[str, Any]]:
        """
        Search for relevant documents.
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of relevant documents with scores
        """
        if not self._initialized:
            if not self.initialize():
                return []
        
        try:
            from app.knowledge.embedding_service import get_embedding_service
            embedding_service = get_embedding_service()
            
            # Create query embedding
            query_embedding = embedding_service.embed(query)
            
            if query_embedding:
                results = self.collection.query(
                    query_embeddings=[query_embedding],
                    n_results=n_results
                )
            else:
                # Fallback to text search
                results = self.collection.query(
                    query_texts=[query],
                    n_results=n_results
                )
            
            # Format results
            documents = []
            if results and results['documents']:
                for i, doc in enumerate(results['documents'][0]):
                    documents.append({
                        'content': doc,
                        'id': results['ids'][0][i] if results['ids'] else None,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results.get('distances') else None
                    })
            
            logger.info(f"Found {len(documents)} relevant documents for query")
            return documents
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    def count(self) -> int:
        """Get document count."""
        if not self._initialized:
            return 0
        try:
            return self.collection.count()
        except:
            return 0
    
    def clear(self) -> bool:
        """Clear all documents from the collection."""
        if not self._initialized:
            return False
        try:
            # Delete and recreate collection
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Glam Pro app support documentation"}
            )
            logger.info("Vector store cleared")
            return True
        except Exception as e:
            logger.error(f"Failed to clear vector store: {e}")
            return False


def get_vector_store() -> VectorStore:
    """Get the global vector store instance."""
    global _vector_store
    
    if _vector_store is None:
        _vector_store = VectorStore()
        _vector_store.initialize()
        
    return _vector_store
