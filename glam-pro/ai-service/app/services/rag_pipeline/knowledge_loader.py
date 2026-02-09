"""
Knowledge file loader for app support.
Loads all Markdown files from the knowledge directory with metadata.

STEP 2 of RAG Pipeline:
- Load all .md files from knowledge/ directory
- Attach minimal metadata (category, topic, path)
- Return structured documents for later chunking and embedding
"""

from pathlib import Path
from typing import List


# Base directory for knowledge files - go up from app/services/rag_pipeline to ai-service root
KNOWLEDGE_BASE_DIR = Path(__file__).parent.parent.parent.parent / "knowledge"


def load_knowledge_documents() -> list[dict]:
    """
    Load all markdown files from the knowledge base and attach minimal metadata.
    
    This function recursively scans the knowledge/ directory for all .md files,
    reads their content, and extracts metadata from the file system.
    
    Returns:
        List of documents, where each document is a dict with:
        {
            "content": "<full markdown text>",
            "metadata": {
                "category": "<folder name>",
                "topic": "<file name without extension>",
                "path": "<relative path>"
            }
        }
    
    Example:
        >>> docs = load_knowledge_documents()
        >>> len(docs)
        16
        >>> docs[0]["metadata"]["category"]
        'core'
    """
    documents = []
    
    # Recursively find all .md files in the knowledge directory
    for md_file in KNOWLEDGE_BASE_DIR.rglob("*.md"):
        # Read file content as UTF-8
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract metadata from file system
        relative_path = md_file.relative_to(KNOWLEDGE_BASE_DIR)
        
        # Category is the parent folder name (core, user, professionals, discovery)
        category = relative_path.parent.name if relative_path.parent.name else "root"
        
        # Topic is the file name without extension
        topic = md_file.stem
        
        # Path is the relative path from knowledge/ directory
        path = str(relative_path).replace("\\", "/")  # Normalize for cross-platform
        
        # Create structured document
        document = {
            "content": content,
            "metadata": {
                "category": category,
                "topic": topic,
                "path": path
            }
        }
        
        documents.append(document)
    
    # Sort documents by path for deterministic ordering
    documents.sort(key=lambda doc: doc["metadata"]["path"])
    
    return documents


# Legacy function for backward compatibility with existing code
def load_knowledge(file_paths: List[str]) -> str:
    """
    Load and concatenate knowledge files.
    
    LEGACY FUNCTION: Kept for backward compatibility with existing chat.py code.
    For new code, use load_knowledge_documents() instead.
    
    Args:
        file_paths: List of file paths relative to knowledge directory
                   (e.g., ["core/home.md", "user/profile.md"])
    
    Returns:
        Concatenated content from all files with separators
        
    Raises:
        FileNotFoundError: If any file does not exist
        ValueError: If file_paths is empty
    """
    if not file_paths:
        raise ValueError("file_paths cannot be empty")
    
    contents = []
    
    for file_path in file_paths:
        # Build full path
        full_path = KNOWLEDGE_BASE_DIR / file_path
        
        # Check if file exists
        if not full_path.exists():
            raise FileNotFoundError(
                f"Knowledge file not found: {file_path}\n"
                f"Expected location: {full_path}"
            )
        
        # Read file content
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Add separator and content
        separator = f"\n\n{'=' * 80}\n"
        separator += f"SOURCE: {file_path}\n"
        separator += f"{'=' * 80}\n\n"
        
        contents.append(separator + content)
    
    # Join all contents
    return "\n".join(contents)


def get_knowledge_file_path(relative_path: str) -> Path:
    """
    Get the full path for a knowledge file.
    
    Args:
        relative_path: Path relative to knowledge directory
        
    Returns:
        Full Path object
    """
    return KNOWLEDGE_BASE_DIR / relative_path


def file_exists(relative_path: str) -> bool:
    """
    Check if a knowledge file exists.
    
    Args:
        relative_path: Path relative to knowledge directory
        
    Returns:
        True if file exists, False otherwise
    """
    return get_knowledge_file_path(relative_path).exists()
