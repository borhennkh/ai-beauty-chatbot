"""
Vector store service for RAG pipeline.
Provides persistent storage and semantic retrieval using ChromaDB.

STEP 5 of RAG Pipeline:
- Store embedded chunks in ChromaDB with persistence
- Perform semantic similarity search for query embeddings
- Return ranked results with metadata and similarity scores
"""

from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings


# ChromaDB persistence directory
PERSIST_DIRECTORY = "./chroma_db"

# Collection name for app support knowledge
COLLECTION_NAME = "glam_pro_app_support"


def _get_chroma_client() -> chromadb.PersistentClient:
    """
    Initialize and return ChromaDB persistent client.
    
    Returns:
        chromadb.PersistentClient: Persistent ChromaDB client instance
    """
    client = chromadb.PersistentClient(
        path=PERSIST_DIRECTORY,
        settings=Settings(anonymized_telemetry=False)
    )
    return client


def _generate_chunk_id(metadata: Dict) -> str:
    """
    Generate unique ID for a chunk based on metadata.
    
    ID format: "<category>_<topic>_<chunk_index>"
    Example: "user_appointments_0"
    
    Args:
        metadata: Chunk metadata containing category, topic, chunk_index
    
    Returns:
        str: Unique chunk ID
    """
    category = metadata["category"]
    topic = metadata["topic"]
    chunk_index = metadata["chunk_index"]
    return f"{category}_{topic}_{chunk_index}"


def build_vector_store(embedded_chunks: List[Dict]) -> None:
    """
    Build or rebuild the ChromaDB vector store from embedded chunks.
    
    This function should run ONCE at startup or via offline script.
    It clears any existing data and indexes all chunks with their embeddings.
    
    The vector store is persisted to disk for reuse across restarts.
    
    Args:
        embedded_chunks: List of chunks from embed_chunks(), each with:
                        {
                            "embedding": [float, ...],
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
        >>> from services.embedding_service import embed_chunks
        >>> docs = load_knowledge_documents()
        >>> chunks = chunk_documents(docs)
        >>> embedded = embed_chunks(chunks)
        >>> build_vector_store(embedded)
        # Vector store built with 80 chunks
    """
    if not embedded_chunks:
        print("Warning: No chunks to store")
        return
    
    # Initialize ChromaDB client
    client = _get_chroma_client()
    
    # Delete existing collection if it exists (clean rebuild)
    try:
        client.delete_collection(name=COLLECTION_NAME)
        print(f"Deleted existing collection: {COLLECTION_NAME}")
    except Exception:
        # Collection doesn't exist yet, which is fine
        pass
    
    # Create new collection
    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "Glam Pro app support knowledge base"}
    )
    
    # Prepare data for batch insertion
    ids = []
    embeddings = []
    documents = []
    metadatas = []
    
    for chunk in embedded_chunks:
        # Generate unique ID
        chunk_id = _generate_chunk_id(chunk["metadata"])
        ids.append(chunk_id)
        
        # Extract embedding
        embeddings.append(chunk["embedding"])
        
        # Extract text (stored as "document" in ChromaDB)
        documents.append(chunk["text"])
        
        # Extract metadata (ChromaDB stores this as-is)
        metadatas.append(chunk["metadata"])
    
    # Add all chunks to collection in batch
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )
    
    # PersistentClient automatically persists to disk
    print(f"✓ Vector store built successfully")
    print(f"  Collection: {COLLECTION_NAME}")
    print(f"  Chunks stored: {len(embedded_chunks)}")
    print(f"  Persist directory: {PERSIST_DIRECTORY}")


def query_vector_store(
    query_embedding: List[float],
    top_k: int = 5,
    filters: Optional[Dict] = None
) -> List[Dict]:
    """
    Query the vector store for most relevant chunks.
    
    Performs semantic similarity search using the query embedding
    and returns the top_k most relevant chunks with their metadata
    and similarity scores.
    
    Args:
        query_embedding: The embedding vector for the user's query (384-dim)
        top_k: Number of results to return (default: 5)
        filters: Optional metadata filters, e.g. {"category": "user"}
    
    Returns:
        List of result dictionaries, each with:
        {
            "text": "<chunk text>",
            "metadata": {
                "category": str,
                "topic": str,
                "path": str,
                "chunk_index": int
            },
            "score": <float>  # similarity score (lower = more similar for distance)
        }
        
        Results are ranked by relevance (most relevant first).
    
    Example:
        >>> from services.embedding_service import embed_chunks
        >>> query_text = "How do I reset my password?"
        >>> query_emb = embed_chunks([{"text": query_text, "metadata": {}}])[0]["embedding"]
        >>> results = query_vector_store(query_emb, top_k=3)
        >>> results[0]["metadata"]["topic"]
        'authentication'
    """
    # Initialize ChromaDB client
    client = _get_chroma_client()
    
    # Load existing collection
    try:
        collection = client.get_collection(name=COLLECTION_NAME)
    except Exception as e:
        print(f"Error: Collection '{COLLECTION_NAME}' not found. Run build_vector_store() first.")
        return []
    
    # Prepare where clause for metadata filtering
    where_clause = None
    if filters:
        where_clause = filters
    
    # Query the collection
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=where_clause
    )
    
    # Check if we got any results
    if not results or not results['documents'] or not results['documents'][0]:
        return []
    
    # Transform ChromaDB results into our expected format
    formatted_results = []
    
    # ChromaDB returns lists of lists, extract the first query's results
    documents = results['documents'][0]
    metadatas = results['metadatas'][0]
    distances = results['distances'][0]
    
    for doc, metadata, distance in zip(documents, metadatas, distances):
        formatted_results.append({
            "text": doc,
            "metadata": metadata,
            "score": distance  # Lower distance = more similar
        })
    
    return formatted_results


def get_vector_store_stats() -> Dict:
    """
    Get statistics about the current vector store.
    
    Useful for debugging and monitoring.
    
    Returns:
        Dict with store statistics:
        {
            "collection_name": str,
            "total_chunks": int,
            "persist_directory": str
        }
    """
    try:
        client = _get_chroma_client()
        collection = client.get_collection(name=COLLECTION_NAME)
        count = collection.count()
        
        return {
            "collection_name": COLLECTION_NAME,
            "total_chunks": count,
            "persist_directory": PERSIST_DIRECTORY
        }
    except Exception as e:
        return {
            "collection_name": COLLECTION_NAME,
            "total_chunks": 0,
            "persist_directory": PERSIST_DIRECTORY,
            "error": str(e)
        }


def initialize_vector_store(force_rebuild: bool = False) -> Dict:
    """
    Initialize vector store on startup.
    
    Checks if vector store exists and has data. Only rebuilds if:
    - force_rebuild is True, OR
    - Collection doesn't exist, OR
    - Collection is empty
    
    This should be called during FastAPI startup.
    
    Args:
        force_rebuild: Force rebuild even if store exists (default: False)
    
    Returns:
        Dict with initialization status:
        {
            "status": "built" | "loaded" | "error",
            "total_chunks": int,
            "message": str
        }
    """
    try:
        # Check if collection exists and has data
        stats = get_vector_store_stats()
        
        if force_rebuild:
            print("Force rebuild requested - rebuilding vector store...")
        elif "error" in stats:
            print("Vector store not found - building for first time...")
        elif stats["total_chunks"] == 0:
            print("Vector store empty - rebuilding...")
        else:
            print(f"✓ Vector store already initialized ({stats['total_chunks']} chunks)")
            return {
                "status": "loaded",
                "total_chunks": stats["total_chunks"],
                "message": "Vector store loaded from disk"
            }
        
        # Need to build - load pipeline
        from app.services.rag_pipeline.knowledge_loader import load_knowledge_documents
        from app.services.rag_pipeline.knowledge_chunker import chunk_documents
        from app.services.rag_pipeline.embedding_service import embed_chunks
        
        print("Loading knowledge base...")
        docs = load_knowledge_documents()
        chunks = chunk_documents(docs)
        embedded = embed_chunks(chunks)
        
        print("Building vector store...")
        build_vector_store(embedded)
        
        return {
            "status": "built",
            "total_chunks": len(embedded),
            "message": f"Vector store built successfully with {len(embedded)} chunks"
        }
        
    except Exception as e:
        print(f"Error initializing vector store: {e}")
        return {
            "status": "error",
            "total_chunks": 0,
            "message": str(e)
        }
