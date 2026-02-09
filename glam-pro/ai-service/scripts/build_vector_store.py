"""
Build the vector store for production use.

This script should be run ONCE at deployment or when knowledge base is updated.
It loads all documents, chunks them, generates embeddings, and stores in ChromaDB.
"""

import sys
sys.path.insert(0, 'app')

from services.knowledge_loader import load_knowledge_documents
from services.knowledge_chunker import chunk_documents
from services.embedding_service import embed_chunks
from services.vector_store import build_vector_store, get_vector_store_stats


def main():
    """Build the vector store from scratch."""
    
    print("=" * 70)
    print("BUILDING GLAM PRO APP SUPPORT VECTOR STORE")
    print("=" * 70)
    
    # STEP 2: Load knowledge documents
    print("\n[STEP 2] Loading knowledge documents...")
    docs = load_knowledge_documents()
    print(f"✓ Loaded {len(docs)} documents")
    
    # STEP 3: Chunk documents
    print("\n[STEP 3] Chunking documents...")
    chunks = chunk_documents(docs)
    print(f"✓ Created {len(chunks)} chunks")
    
    # STEP 4: Generate embeddings
    print("\n[STEP 4] Generating embeddings...")
    embedded_chunks = embed_chunks(chunks)
    print(f"✓ Generated {len(embedded_chunks)} embeddings")
    
    # STEP 5: Build vector store
    print("\n[STEP 5] Building vector store...")
    build_vector_store(embedded_chunks)
    
    # Verify
    print("\n" + "=" * 70)
    print("VERIFICATION")
    print("=" * 70)
    
    stats = get_vector_store_stats()
    print(f"\nVector Store Statistics:")
    print(f"  Collection: {stats['collection_name']}")
    print(f"  Total chunks: {stats['total_chunks']}")
    print(f"  Persist directory: {stats['persist_directory']}")
    
    print("\n" + "=" * 70)
    print("✅ VECTOR STORE READY FOR PRODUCTION")
    print("=" * 70)
    print("\nThe vector store is now available for semantic search.")
    print("It will persist across server restarts.")
    print("\nUsage in code:")
    print("  from services.vector_store import query_vector_store")
    print("  results = query_vector_store(query_embedding, top_k=5)")


if __name__ == "__main__":
    main()
