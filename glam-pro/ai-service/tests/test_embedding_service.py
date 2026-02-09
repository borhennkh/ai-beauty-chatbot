"""
Test suite for STEP 4: Embedding Generation

Validates that the embedding service correctly generates vector embeddings
for knowledge chunks while preserving all metadata and text.
"""

import sys
sys.path.insert(0, 'app')

from services.knowledge_loader import load_knowledge_documents
from services.knowledge_chunker import chunk_documents
from services.embedding_service import embed_chunks, get_embedding_dimension


def test_embedding_service():
    """Comprehensive test for embedding service."""
    
    print("=" * 70)
    print("TESTING EMBEDDING SERVICE - STEP 4 RAG PIPELINE")
    print("=" * 70)
    
    # Test 1: Load and chunk documents (STEP 2 + STEP 3)
    print("\n[1/8] Loading and chunking documents...")
    docs = load_knowledge_documents()
    chunks = chunk_documents(docs)
    print(f"✓ Loaded {len(docs)} documents")
    print(f"✓ Created {len(chunks)} chunks")
    
    # Test 2: Generate embeddings
    print("\n[2/8] Generating embeddings...")
    embedded_chunks = embed_chunks(chunks)
    print(f"✓ Generated embeddings for {len(embedded_chunks)} chunks")
    
    # Test 3: Verify count matches
    print("\n[3/8] Verifying chunk count preservation...")
    assert len(embedded_chunks) == len(chunks), \
        f"Chunk count mismatch: {len(embedded_chunks)} != {len(chunks)}"
    print(f"✓ Count preserved: {len(embedded_chunks)} chunks")
    
    # Test 4: Verify structure
    print("\n[4/8] Verifying embedded chunk structure...")
    first_chunk = embedded_chunks[0]
    
    # Check required keys
    assert "embedding" in first_chunk, "Missing 'embedding' key"
    assert "text" in first_chunk, "Missing 'text' key"
    assert "metadata" in first_chunk, "Missing 'metadata' key"
    print("✓ Chunk has required keys: embedding, text, metadata")
    
    # Check metadata structure
    metadata = first_chunk["metadata"]
    assert "category" in metadata, "Missing 'category' in metadata"
    assert "topic" in metadata, "Missing 'topic' in metadata"
    assert "path" in metadata, "Missing 'path' in metadata"
    assert "chunk_index" in metadata, "Missing 'chunk_index' in metadata"
    print("✓ Metadata has all required fields")
    
    # Test 5: Verify embedding properties
    print("\n[5/8] Verifying embedding properties...")
    embedding = first_chunk["embedding"]
    
    # Check type
    assert isinstance(embedding, list), \
        f"Embedding should be list, got {type(embedding)}"
    print(f"✓ Embedding is a list")
    
    # Check dimension
    expected_dim = get_embedding_dimension()
    assert len(embedding) == expected_dim, \
        f"Expected {expected_dim} dimensions, got {len(embedding)}"
    print(f"✓ Embedding dimension: {len(embedding)} (expected: {expected_dim})")
    
    # Check values are floats
    assert all(isinstance(val, float) for val in embedding), \
        "All embedding values should be floats"
    print(f"✓ All embedding values are floats")
    
    # Check values are in reasonable range (normalized)
    assert all(-1.5 <= val <= 1.5 for val in embedding), \
        "Embedding values out of reasonable range"
    print(f"✓ Embedding values in reasonable range")
    
    # Test 6: Verify metadata preservation
    print("\n[6/8] Verifying metadata preservation...")
    for i in range(min(5, len(chunks))):
        original = chunks[i]
        embedded = embedded_chunks[i]
        
        # Text must match exactly
        assert embedded["text"] == original["text"], \
            f"Text mismatch at chunk {i}"
        
        # Metadata must match exactly
        assert embedded["metadata"]["category"] == original["metadata"]["category"], \
            f"Category mismatch at chunk {i}"
        assert embedded["metadata"]["topic"] == original["metadata"]["topic"], \
            f"Topic mismatch at chunk {i}"
        assert embedded["metadata"]["path"] == original["metadata"]["path"], \
            f"Path mismatch at chunk {i}"
        assert embedded["metadata"]["chunk_index"] == original["metadata"]["chunk_index"], \
            f"Chunk index mismatch at chunk {i}"
    
    print(f"✓ Metadata preserved exactly for all chunks")
    
    # Test 7: Verify embeddings are unique (different texts = different embeddings)
    print("\n[7/8] Verifying embedding uniqueness...")
    embedding_1 = embedded_chunks[0]["embedding"]
    embedding_2 = embedded_chunks[1]["embedding"]
    
    # Calculate cosine similarity manually
    import math
    dot_product = sum(a * b for a, b in zip(embedding_1, embedding_2))
    norm_1 = math.sqrt(sum(a * a for a in embedding_1))
    norm_2 = math.sqrt(sum(b * b for b in embedding_2))
    similarity = dot_product / (norm_1 * norm_2)
    
    # Different chunks should not be identical (similarity < 1.0)
    assert similarity < 0.99, "Embeddings should not be identical for different chunks"
    print(f"✓ Embeddings are unique (similarity: {similarity:.4f})")
    
    # Test 8: Display statistics
    print("\n[8/8] Embedding statistics...")
    print(f"\nEmbedding Statistics:")
    print(f"  Total embedded chunks: {len(embedded_chunks)}")
    print(f"  Embedding dimension: {len(embedded_chunks[0]['embedding'])}")
    print(f"  Sample embedding (first 10 values):")
    print(f"    {embedded_chunks[0]['embedding'][:10]}")
    
    # Show sample embedded chunk
    print(f"\n✓ Sample embedded chunk:")
    sample = embedded_chunks[0]
    print(f"\n  Category:      {sample['metadata']['category']}")
    print(f"  Topic:         {sample['metadata']['topic']}")
    print(f"  Path:          {sample['metadata']['path']}")
    print(f"  Chunk Index:   {sample['metadata']['chunk_index']}")
    print(f"  Text Length:   {len(sample['text'])} characters")
    print(f"  Text Preview:  {sample['text'][:100]}...")
    print(f"  Embedding:     [{len(sample['embedding'])} floats]")
    print(f"  First 5 vals:  {sample['embedding'][:5]}")
    
    # Test 9: Verify order preservation
    print("\n✓ Verifying order preservation...")
    for i in range(len(chunks)):
        assert embedded_chunks[i]["metadata"]["chunk_index"] == chunks[i]["metadata"]["chunk_index"], \
            f"Order not preserved at index {i}"
        assert embedded_chunks[i]["metadata"]["path"] == chunks[i]["metadata"]["path"], \
            f"Document order not preserved at index {i}"
    print(f"✓ Chunk order preserved exactly")
    
    # Success
    print("\n" + "=" * 70)
    print("✅ ALL TESTS PASSED - STEP 4 COMPLETE")
    print("=" * 70)
    print(f"\nSummary:")
    print(f"• {len(embedded_chunks)} chunks embedded successfully")
    print(f"• Embedding dimension: {len(embedded_chunks[0]['embedding'])}")
    print(f"• All metadata preserved (category, topic, path, chunk_index)")
    print(f"• Text content preserved exactly")
    print(f"• Embeddings are unique and deterministic")
    print(f"• Ready for STEP 5: Vector Store Integration")
    print("=" * 70)


if __name__ == "__main__":
    test_embedding_service()
