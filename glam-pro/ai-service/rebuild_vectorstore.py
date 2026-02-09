"""
Rebuild the vector store with all knowledge base documents.
"""
import sys
sys.path.insert(0, 'app')

from app.services.rag_pipeline.knowledge_loader import load_knowledge_documents
from app.services.rag_pipeline.knowledge_chunker import chunk_documents
from app.services.rag_pipeline.embedding_service import embed_chunks
from app.services.rag_pipeline.vector_store import build_vector_store, get_vector_store_stats

def main():
    print("=" * 70)
    print("REBUILDING GLAM PRO VECTOR STORE")
    print("=" * 70)
    
    # Load knowledge documents
    print("\n[1/4] Loading knowledge documents...")
    docs = load_knowledge_documents()
    print(f"✅ Loaded {len(docs)} documents from knowledge base")
    
    if len(docs) == 0:
        print("❌ ERROR: No documents found!")
        return 1
    
    # Chunk documents
    print("\n[2/4] Chunking documents...")
    chunks = chunk_documents(docs)
    print(f"✅ Created {len(chunks)} chunks")
    
    # Generate embeddings
    print("\n[3/4] Generating embeddings (this may take a while)...")
    embedded_chunks = embed_chunks(chunks)
    print(f"✅ Generated {len(embedded_chunks)} embeddings")
    
    # Build vector store
    print("\n[4/4] Building vector store...")
    build_vector_store(embedded_chunks)
    print("✅ Vector store built successfully!")
    
    # Verify
    stats = get_vector_store_stats()
    print("\n" + "=" * 70)
    print("VERIFICATION")
    print("=" * 70)
    print(f"Collection: {stats['collection_name']}")
    print(f"Total chunks: {stats['total_chunks']}")
    print(f"Persist directory: {stats['persist_directory']}")
    
    if stats['total_chunks'] > 0:
        print("\n🎉 SUCCESS! Vector store is ready for app support queries!")
        return 0
    else:
        print("\n❌ WARNING: Vector store is empty!")
        return 1

if __name__ == "__main__":
    exit(main())
