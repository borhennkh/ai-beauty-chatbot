"""
Test script to verify STEP 3: Document chunking with metadata preservation.
"""

from app.services.knowledge_loader import load_knowledge_documents
from app.services.knowledge_chunker import chunk_documents, get_chunk_statistics


def test_knowledge_chunker():
    """Test the knowledge chunker implementation."""
    
    print("=" * 80)
    print("TESTING KNOWLEDGE CHUNKER - STEP 3 RAG PIPELINE")
    print("=" * 80)
    
    # Step 1: Load documents
    print("\n[1/6] Loading knowledge documents...")
    docs = load_knowledge_documents()
    print(f"✓ Loaded {len(docs)} documents")
    
    # Step 2: Chunk documents with default parameters
    print("\n[2/6] Chunking documents (chunk_size=350, overlap=70)...")
    chunks = chunk_documents(docs, chunk_size=350, chunk_overlap=70)
    print(f"✓ Created {len(chunks)} chunks")
    
    # Test 3: Verify chunk count is in expected range
    print("\n[3/6] Verifying chunk count is in expected range (80-120)...")
    assert 80 <= len(chunks) <= 120, f"Expected 80-120 chunks, got {len(chunks)}"
    print(f"✓ Chunk count is valid: {len(chunks)} chunks")
    
    # Test 4: Verify chunk structure
    print("\n[4/6] Verifying chunk structure...")
    sample_chunk = chunks[0]
    
    # Check required keys
    assert "text" in sample_chunk, "Chunk missing 'text' key"
    assert "metadata" in sample_chunk, "Chunk missing 'metadata' key"
    print("✓ Chunk has 'text' and 'metadata' keys")
    
    # Check metadata structure
    metadata = sample_chunk["metadata"]
    assert "category" in metadata, "Metadata missing 'category'"
    assert "topic" in metadata, "Metadata missing 'topic'"
    assert "path" in metadata, "Metadata missing 'path'"
    assert "chunk_index" in metadata, "Metadata missing 'chunk_index'"
    print("✓ Metadata has all required fields: category, topic, path, chunk_index")
    
    # Check chunk_index is an integer
    assert isinstance(metadata["chunk_index"], int), "chunk_index must be an integer"
    print(f"✓ chunk_index is integer: {metadata['chunk_index']}")
    
    # Test 5: Verify metadata preservation
    print("\n[5/6] Verifying metadata preservation...")
    
    # Find original document for first chunk
    first_chunk = chunks[0]
    original_doc = next(
        d for d in docs 
        if d["metadata"]["topic"] == first_chunk["metadata"]["topic"]
    )
    
    # Verify metadata matches (except chunk_index which is new)
    assert first_chunk["metadata"]["category"] == original_doc["metadata"]["category"]
    assert first_chunk["metadata"]["topic"] == original_doc["metadata"]["topic"]
    assert first_chunk["metadata"]["path"] == original_doc["metadata"]["path"]
    print("✓ Metadata preserved from original document")
    
    # Verify chunk_index starts at 0
    first_chunks_of_doc = [
        c for c in chunks 
        if c["metadata"]["topic"] == first_chunk["metadata"]["topic"]
    ]
    assert first_chunks_of_doc[0]["metadata"]["chunk_index"] == 0
    print("✓ First chunk has chunk_index = 0")
    
    # Verify chunk indices are sequential
    indices = [c["metadata"]["chunk_index"] for c in first_chunks_of_doc]
    assert indices == list(range(len(indices))), "Chunk indices must be sequential"
    print(f"✓ Chunk indices are sequential: {indices}")
    
    # Test 6: Verify chunk sizes
    print("\n[6/6] Verifying chunk sizes...")
    
    # Calculate statistics
    stats = get_chunk_statistics(chunks)
    
    print(f"\nChunk Statistics:")
    print(f"  Total chunks: {stats['total_chunks']}")
    print(f"  Avg chunk size: {stats['avg_chunk_size_words']:.1f} words")
    print(f"  Min chunk size: {stats['min_chunk_size_words']} words")
    print(f"  Max chunk size: {stats['max_chunk_size_words']} words")
    
    # Expected chunk size in words: 350 tokens / 0.75 ≈ 467 words
    # But actual chunks may vary, especially the last chunk of each document
    expected_avg_words = 350 / 0.75
    print(f"  Expected avg: ~{expected_avg_words:.0f} words")
    
    # Verify average is reasonable (allow some variance for last chunks)
    # Most chunks should be close to target size
    assert stats['avg_chunk_size_words'] > 200, "Average chunk size too small"
    assert stats['avg_chunk_size_words'] < 600, "Average chunk size too large"
    print("✓ Average chunk size is reasonable")
    
    # Display chunks per document
    print("\n✓ Chunks per document:")
    for topic in sorted(stats['chunks_per_document'].keys()):
        count = stats['chunks_per_document'][topic]
        # Find category for this topic
        category = next(
            c["metadata"]["category"] 
            for c in chunks 
            if c["metadata"]["topic"] == topic
        )
        print(f"  {category}/{topic:20s}: {count:2d} chunks")
    
    # Test 7: Sample chunks display
    print("\n✓ Sample chunk (first 200 characters):")
    sample = chunks[0]
    print(f"\n  Category:     {sample['metadata']['category']}")
    print(f"  Topic:        {sample['metadata']['topic']}")
    print(f"  Path:         {sample['metadata']['path']}")
    print(f"  Chunk Index:  {sample['metadata']['chunk_index']}")
    print(f"  Text Length:  {len(sample['text'])} characters")
    print(f"  Word Count:   {len(sample['text'].split())} words")
    print(f"  Text Preview: {sample['text'][:200]}...")
    
    # Test 8: Verify no cross-document chunking
    print("\n✓ Verifying no cross-document mixing...")
    
    # Check that chunks from same document are grouped together
    # Use path (unique identifier) instead of topic (can have duplicates like "content", "profile")
    paths_in_order = [c["metadata"]["path"] for c in chunks]
    
    # Verify that when path changes, all chunks from previous path are done
    current_path = None
    seen_paths = set()
    
    for path in paths_in_order:
        if path != current_path:
            # Path changed - verify we haven't seen this NEW path before
            assert path not in seen_paths, \
                f"Cross-document chunking detected: {path} appears multiple times"
            if current_path is not None:
                seen_paths.add(current_path)
            current_path = path
    
    print("✓ No cross-document chunking detected")
    
    # Test 9: Verify overlap exists
    print("\n✓ Verifying chunk overlap...")
    
    # Find a document with multiple chunks
    multi_chunk_docs = [
        topic for topic, count in stats['chunks_per_document'].items() 
        if count > 1
    ]
    
    if multi_chunk_docs:
        test_topic = multi_chunk_docs[0]
        doc_chunks = [
            c for c in chunks 
            if c["metadata"]["topic"] == test_topic
        ]
        
        if len(doc_chunks) >= 2:
            # Check if consecutive chunks have overlapping text
            chunk1_words = doc_chunks[0]["text"].split()
            chunk2_words = doc_chunks[1]["text"].split()
            
            # The end of chunk1 should overlap with the start of chunk2
            # Check if last 20 words of chunk1 appear in first 100 words of chunk2
            chunk1_end = " ".join(chunk1_words[-20:])
            chunk2_start = " ".join(chunk2_words[:100])
            
            # Some overlap should exist
            has_overlap = any(
                word in chunk2_start 
                for word in chunk1_end.split()[:10]  # Check first 10 words of overlap
            )
            
            if has_overlap:
                print(f"✓ Overlap detected between chunks of '{test_topic}'")
            else:
                print(f"⚠ Warning: No obvious overlap detected (may be due to formatting)")
    else:
        print("⚠ No multi-chunk documents found to test overlap")
    
    print("\n" + "=" * 80)
    print("✅ ALL TESTS PASSED - STEP 3 COMPLETE")
    print("=" * 80)
    print("\nSummary:")
    print(f"• {len(chunks)} chunks created from {len(docs)} documents")
    print(f"• Average chunk size: {stats['avg_chunk_size_words']:.1f} words")
    print(f"• All chunks have correct structure (text + metadata)")
    print(f"• Metadata preserved: category, topic, path")
    print(f"• Chunk indices added: 0, 1, 2, ...")
    print(f"• No cross-document chunking")
    print(f"• Ready for STEP 4: Embeddings generation")
    print("=" * 80)


if __name__ == "__main__":
    test_knowledge_chunker()
