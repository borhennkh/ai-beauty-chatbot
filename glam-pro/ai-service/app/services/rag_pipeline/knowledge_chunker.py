"""
Document chunker for RAG pipeline.
Splits knowledge documents into smaller, overlapping chunks for semantic search.

STEP 3 of RAG Pipeline:
- Split documents into chunks of 300-400 tokens
- Use 50-80 token overlap between chunks
- Preserve all metadata from source documents
- Add chunk_index to track position within document
"""

from typing import List, Dict


# Token-to-word conversion ratio
# Research shows 1 token ≈ 0.75 words on average for English text
TOKEN_TO_WORD_RATIO = 0.75


def chunk_documents(
    documents: List[Dict],
    chunk_size: int = 350,
    chunk_overlap: int = 70
) -> List[Dict]:
    """
    Split knowledge documents into overlapping chunks while preserving metadata.
    
    Each document is split into multiple chunks of approximately equal size with
    overlap to preserve context across chunk boundaries. All metadata from the
    source document is preserved, and a chunk_index is added to track position.
    
    Args:
        documents: List of documents from load_knowledge_documents(), each with:
                   {"content": str, "metadata": {"category": str, "topic": str, "path": str}}
        chunk_size: Target chunk size in tokens (default: 350)
        chunk_overlap: Overlap between consecutive chunks in tokens (default: 70)
    
    Returns:
        List of chunks, where each chunk is:
        {
            "text": "<chunk text>",
            "metadata": {
                "category": "<same as source>",
                "topic": "<same as source>",
                "path": "<same as source>",
                "chunk_index": <int>
            }
        }
    
    Example:
        >>> docs = load_knowledge_documents()
        >>> chunks = chunk_documents(docs, chunk_size=350, chunk_overlap=70)
        >>> len(chunks)  # Should be ~80-120 chunks for 16 documents
        95
        >>> chunks[0]["metadata"]["chunk_index"]
        0
    """
    all_chunks = []
    
    # Process each document independently
    for doc in documents:
        content = doc["content"]
        metadata = doc["metadata"]
        
        # Split document into chunks
        doc_chunks = _split_text_into_chunks(content, chunk_size, chunk_overlap)
        
        # Create structured chunk objects with metadata
        for chunk_index, chunk_text in enumerate(doc_chunks):
            chunk = {
                "text": chunk_text,
                "metadata": {
                    "category": metadata["category"],
                    "topic": metadata["topic"],
                    "path": metadata["path"],
                    "chunk_index": chunk_index
                }
            }
            all_chunks.append(chunk)
    
    return all_chunks


def _split_text_into_chunks(
    text: str,
    chunk_size: int,
    chunk_overlap: int
) -> List[str]:
    """
    Split text into overlapping chunks using word-based approximation.
    
    Since we don't have access to a tokenizer, we use word count as a proxy.
    Conversion: 1 token ≈ 0.75 words, so we convert token counts to word counts.
    
    Args:
        text: The text to split
        chunk_size: Target size in tokens
        chunk_overlap: Overlap size in tokens
    
    Returns:
        List of text chunks
    """
    # Convert token counts to word counts
    # 1 token ≈ 0.75 words, so to get N tokens we need N × 0.75 words
    chunk_size_words = int(chunk_size * TOKEN_TO_WORD_RATIO)
    overlap_words = int(chunk_overlap * TOKEN_TO_WORD_RATIO)
    
    # Split text into words (simple whitespace split)
    words = text.split()
    
    # If text is shorter than one chunk, return as single chunk
    if len(words) <= chunk_size_words:
        return [text]
    
    chunks = []
    start = 0
    
    # Create overlapping chunks
    while start < len(words):
        # Calculate end position for this chunk
        end = start + chunk_size_words
        
        # Extract chunk words
        chunk_words = words[start:end]
        
        # Join words back into text
        chunk_text = " ".join(chunk_words)
        chunks.append(chunk_text)
        
        # If we've reached the end, stop
        if end >= len(words):
            break
        
        # Move start position forward by (chunk_size - overlap)
        # This creates the overlap between consecutive chunks
        start += (chunk_size_words - overlap_words)
    
    return chunks


def get_chunk_statistics(chunks: List[Dict]) -> Dict:
    """
    Calculate statistics about the chunked documents.
    
    Useful for validation and tuning chunk parameters.
    
    Args:
        chunks: List of chunks from chunk_documents()
    
    Returns:
        Dictionary with statistics:
        {
            "total_chunks": int,
            "chunks_per_document": dict,  # {topic: count}
            "avg_chunk_size_words": float,
            "min_chunk_size_words": int,
            "max_chunk_size_words": int
        }
    """
    if not chunks:
        return {
            "total_chunks": 0,
            "chunks_per_document": {},
            "avg_chunk_size_words": 0,
            "min_chunk_size_words": 0,
            "max_chunk_size_words": 0
        }
    
    # Count chunks per document (topic)
    chunks_per_doc = {}
    chunk_sizes = []
    
    for chunk in chunks:
        topic = chunk["metadata"]["topic"]
        chunks_per_doc[topic] = chunks_per_doc.get(topic, 0) + 1
        
        # Calculate word count for this chunk
        word_count = len(chunk["text"].split())
        chunk_sizes.append(word_count)
    
    return {
        "total_chunks": len(chunks),
        "chunks_per_document": chunks_per_doc,
        "avg_chunk_size_words": sum(chunk_sizes) / len(chunk_sizes) if chunk_sizes else 0,
        "min_chunk_size_words": min(chunk_sizes) if chunk_sizes else 0,
        "max_chunk_size_words": max(chunk_sizes) if chunk_sizes else 0
    }
