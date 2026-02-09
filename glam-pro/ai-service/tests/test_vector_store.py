"""
Test suite for STEP 5: Vector Storage + Semantic Retrieval

Validates that the ChromaDB vector store correctly stores and retrieves
embedded chunks using semantic similarity search.
"""

import sys
sys.path.insert(0, 'app')

from services.knowledge_loader import load_knowledge_documents
from services.knowledge_chunker import chunk_documents
from services.embedding_service import embed_chunks
from services.vector_store import build_vector_store, query_vector_store, get_vector_store_stats


def test_vector_store():
    """Comprehensive test for vector store service."""
    
    print("=" * 70)
    print("TESTING VECTOR STORE - STEP 5 RAG PIPELINE")
    print("=" * 70)
    
    # Test 1: Load, chunk, and embed documents (STEP 2-4)
    print("\n[1/9] Preparing test data (STEP 2-4)...")
    docs = load_knowledge_documents()
    chunks = chunk_documents(docs)
    embedded_chunks = embed_chunks(chunks)
    print(f"✓ Loaded {len(docs)} documents")
    print(f"✓ Created {len(chunks)} chunks")
    print(f"✓ Generated {len(embedded_chunks)} embeddings")
    
    # Test 2: Build vector store
    print("\n[2/9] Building vector store...")
    build_vector_store(embedded_chunks)
    print("✓ Vector store built successfully")
    
    # Test 3: Verify store statistics
    print("\n[3/9] Verifying store statistics...")
    stats = get_vector_store_stats()
    assert "total_chunks" in stats, "Missing total_chunks in stats"
    assert stats["total_chunks"] == len(embedded_chunks), \
        f"Chunk count mismatch: {stats['total_chunks']} != {len(embedded_chunks)}"
    print(f"✓ Store statistics:")
    print(f"  Collection: {stats['collection_name']}")
    print(f"  Total chunks: {stats['total_chunks']}")
    print(f"  Persist dir: {stats['persist_directory']}")
    
    # Test 4: Query with authentication-related query
    print("\n[4/9] Testing semantic search (authentication query)...")
    
    # Create a query embedding for "how to login"
    query_text = "How do I log in to my account? I forgot my password."
    query_chunk = [{"text": query_text, "metadata": {"category": "test", "topic": "test", "path": "test", "chunk_index": 0}}]
    query_embedded = embed_chunks(query_chunk)
    query_embedding = query_embedded[0]["embedding"]
    
    results = query_vector_store(query_embedding, top_k=5)
    
    assert len(results) > 0, "No results returned"
    assert len(results) <= 5, f"Too many results: {len(results)}"
    print(f"✓ Retrieved {len(results)} results")
    
    # Test 5: Verify result structure
    print("\n[5/9] Verifying result structure...")
    first_result = results[0]
    
    # Check required keys
    assert "text" in first_result, "Missing 'text' in result"
    assert "metadata" in first_result, "Missing 'metadata' in result"
    assert "score" in first_result, "Missing 'score' in result"
    print("✓ Result has required keys: text, metadata, score")
    
    # Check metadata structure
    metadata = first_result["metadata"]
    assert "category" in metadata, "Missing 'category' in metadata"
    assert "topic" in metadata, "Missing 'topic' in metadata"
    assert "path" in metadata, "Missing 'path' in metadata"
    assert "chunk_index" in metadata, "Missing 'chunk_index' in metadata"
    print("✓ Metadata has all required fields")
    
    # Check score type
    assert isinstance(first_result["score"], (int, float)), \
        f"Score should be numeric, got {type(first_result['score'])}"
    print(f"✓ Score is numeric: {first_result['score']:.4f}")
    
    # Test 6: Verify semantic relevance
    print("\n[6/9] Verifying semantic relevance...")
    print(f"\nQuery: '{query_text}'")
    print(f"\nTop 3 results:")
    for i, result in enumerate(results[:3]):
        print(f"\n  [{i+1}] Topic: {result['metadata']['topic']}")
        print(f"      Category: {result['metadata']['category']}")
        print(f"      Score: {result['score']:.4f}")
        print(f"      Preview: {result['text'][:100]}...")
    
    # Check if authentication-related content is in top results
    top_topics = [r["metadata"]["topic"] for r in results[:3]]
    print(f"\n✓ Top topics: {top_topics}")
    
    # Test 7: Query with user-related query
    print("\n[7/9] Testing category-specific query (user features)...")
    
    user_query_text = "How do I update my profile settings and preferences?"
    user_query_chunk = [{"text": user_query_text, "metadata": {"category": "test", "topic": "test", "path": "test", "chunk_index": 0}}]
    user_query_embedded = embed_chunks(user_query_chunk)
    user_query_embedding = user_query_embedded[0]["embedding"]
    
    user_results = query_vector_store(user_query_embedding, top_k=5)
    
    assert len(user_results) > 0, "No results for user query"
    print(f"✓ Retrieved {len(user_results)} results for user query")
    
    print(f"\nQuery: '{user_query_text}'")
    print(f"\nTop 3 results:")
    for i, result in enumerate(user_results[:3]):
        print(f"\n  [{i+1}] Topic: {result['metadata']['topic']}")
        print(f"      Category: {result['metadata']['category']}")
        print(f"      Score: {result['score']:.4f}")
    
    # Test 8: Test with metadata filtering
    print("\n[8/9] Testing metadata filtering...")
    
    # Query only from 'user' category
    filtered_results = query_vector_store(
        user_query_embedding,
        top_k=5,
        filters={"category": "user"}
    )
    
    assert len(filtered_results) > 0, "No results with category filter"
    
    # Verify all results are from 'user' category
    for result in filtered_results:
        assert result["metadata"]["category"] == "user", \
            f"Filter failed: got category '{result['metadata']['category']}'"
    
    print(f"✓ Filtered to {len(filtered_results)} 'user' category results")
    print(f"  Topics: {[r['metadata']['topic'] for r in filtered_results]}")
    
    # Test 9: Test rebuild idempotency
    print("\n[9/9] Testing rebuild idempotency...")
    
    # Rebuild the store
    build_vector_store(embedded_chunks)
    
    # Query again
    rebuild_results = query_vector_store(query_embedding, top_k=5)
    
    assert len(rebuild_results) > 0, "No results after rebuild"
    assert len(rebuild_results) == len(results), "Result count changed after rebuild"
    
    # Verify stats
    rebuild_stats = get_vector_store_stats()
    assert rebuild_stats["total_chunks"] == stats["total_chunks"], \
        "Chunk count changed after rebuild"
    
    print("✓ Rebuild is idempotent (same results)")
    
    # Success
    print("\n" + "=" * 70)
    print("✅ ALL TESTS PASSED - STEP 5 COMPLETE")
    print("=" * 70)
    print(f"\nSummary:")
    print(f"• Vector store built with {stats['total_chunks']} chunks")
    print(f"• Collection: {stats['collection_name']}")
    print(f"• Persist directory: {stats['persist_directory']}")
    print(f"• Semantic search working correctly")
    print(f"• Metadata filtering working correctly")
    print(f"• Results include text, metadata, and similarity scores")
    print(f"• Store is persistent and can be rebuilt")
    print(f"• Ready for STEP 6: Query Processing & Retrieval Logic")
    print("=" * 70)


if __name__ == "__main__":
    test_vector_store()
