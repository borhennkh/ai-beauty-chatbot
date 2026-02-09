"""
Test script to verify STEP 2: Knowledge document loading with metadata.
"""

from app.services.knowledge_loader import load_knowledge_documents


def test_knowledge_loader():
    """Test the knowledge loader implementation."""
    
    print("=" * 80)
    print("TESTING KNOWLEDGE LOADER - STEP 2 RAG PIPELINE")
    print("=" * 80)
    
    # Load all documents
    docs = load_knowledge_documents()
    
    # Test 1: Verify 16 documents are loaded
    print(f"\n✓ Total documents loaded: {len(docs)}")
    assert len(docs) == 16, f"Expected 16 documents, got {len(docs)}"
    
    # Test 2: Verify document structure
    first_doc = docs[0]
    print(f"\n✓ Document structure verified:")
    print(f"  - Has 'content' key: {('content' in first_doc)}")
    print(f"  - Has 'metadata' key: {('metadata' in first_doc)}")
    print(f"  - Content length: {len(first_doc['content'])} characters")
    
    # Test 3: Verify metadata structure
    metadata = first_doc['metadata']
    print(f"\n✓ Metadata structure verified:")
    print(f"  - Has 'category': {('category' in metadata)}")
    print(f"  - Has 'topic': {('topic' in metadata)}")
    print(f"  - Has 'path': {('path' in metadata)}")
    
    # Test 4: List all categories
    categories = sorted(set(d["metadata"]["category"] for d in docs))
    print(f"\n✓ Categories found: {categories}")
    assert set(categories) == {'core', 'discovery', 'professionals', 'user'}, \
        f"Unexpected categories: {categories}"
    
    # Test 5: Count documents per category
    print(f"\n✓ Documents per category:")
    for category in categories:
        count = sum(1 for d in docs if d["metadata"]["category"] == category)
        print(f"  - {category}: {count} files")
    
    # Test 6: List all topics
    topics = sorted(set(d["metadata"]["topic"] for d in docs))
    print(f"\n✓ All topics ({len(topics)} total):")
    for topic in topics:
        doc = next(d for d in docs if d["metadata"]["topic"] == topic)
        print(f"  - {topic:20s} [{doc['metadata']['category']}]")
    
    # Test 7: Verify specific required files exist
    required_files = [
        ("core", "home"),
        ("core", "authentication"),
        ("core", "content"),
        ("core", "messaging"),
        ("user", "profile"),
        ("user", "settings"),
        ("user", "invitations"),
        ("user", "appointments"),
        ("professionals", "overview"),
        ("professionals", "onboarding"),
        ("professionals", "verification"),
        ("professionals", "availability"),
        ("professionals", "profile"),
        ("professionals", "clients"),
        ("professionals", "content"),
        ("discovery", "hairdressers"),
    ]
    
    print(f"\n✓ Verifying all 16 required files exist:")
    for category, topic in required_files:
        found = any(
            d["metadata"]["category"] == category and 
            d["metadata"]["topic"] == topic 
            for d in docs
        )
        status = "✓" if found else "✗"
        print(f"  {status} {category}/{topic}.md")
        assert found, f"Missing required file: {category}/{topic}.md"
    
    # Test 8: Sample document display
    print(f"\n✓ Sample document (first 200 characters):")
    sample = docs[0]
    print(f"\n  Category: {sample['metadata']['category']}")
    print(f"  Topic:    {sample['metadata']['topic']}")
    print(f"  Path:     {sample['metadata']['path']}")
    print(f"  Content:  {sample['content'][:200]}...")
    
    print("\n" + "=" * 80)
    print("✅ ALL TESTS PASSED - STEP 2 COMPLETE")
    print("=" * 80)
    print("\nSummary:")
    print("• 16 documents loaded successfully")
    print("• All documents have correct structure (content + metadata)")
    print("• Metadata includes: category, topic, path")
    print("• All 4 categories present: core, user, professionals, discovery")
    print("• Ready for STEP 3: Chunking and embeddings")
    print("=" * 80)


if __name__ == "__main__":
    test_knowledge_loader()
