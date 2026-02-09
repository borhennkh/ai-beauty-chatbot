"""
App Support Handler Module with RAG

Handles questions about the Glam Pro mobile app using:
- Vector store for semantic search
- RAG (Retrieval Augmented Generation) for context-aware responses
- LLM to synthesize answers from retrieved documents
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Fallback response when RAG is unavailable
FALLBACK_RESPONSE = """I'd be happy to help with the Glam Pro app! 

For immediate assistance:
📧 Email: support@glampro.com
📱 In-app: Settings → Help & Support
🌐 Help Center: help.glampro.com

Could you tell me more about what you need help with?"""


async def get_app_support_response_with_rag(message: str) -> Dict[str, Any]:
    """
    Get app support response using RAG.
    
    Args:
        message: User's app support question
        
    Returns:
        Dict with 'response' and 'sources'
    """
    try:
        from app.knowledge.vector_store import get_vector_store
        from app.services.llm.ai_service import get_http_client
        import os
        
        vector_store = get_vector_store()
        
        # Check if vector store has documents
        doc_count = vector_store.count()
        if doc_count == 0:
            logger.warning("Vector store empty - loading documents...")
            await load_knowledge_base()
            doc_count = vector_store.count()
        
        logger.info(f"Searching vector store ({doc_count} documents) for: {message[:50]}...")
        
        # Search for relevant documents
        results = vector_store.search(message, n_results=3)
        
        if not results:
            logger.warning("No relevant documents found")
            return {
                "response": FALLBACK_RESPONSE,
                "sources": []
            }
        
        # Build context from retrieved documents
        context_parts = []
        sources = []
        
        for i, doc in enumerate(results, 1):
            context_parts.append(f"[Document {i}]\n{doc['content']}")
            if doc.get('metadata', {}).get('topic'):
                sources.append(doc['metadata']['topic'])
        
        context = "\n\n".join(context_parts)
        
        logger.info(f"Found {len(results)} relevant documents, generating response...")
        
        # Generate response using LLM with context
        response_text = await generate_rag_response(message, context)
        
        return {
            "response": response_text,
            "sources": sources
        }
        
    except Exception as e:
        logger.error(f"RAG error: {e}")
        import traceback
        traceback.print_exc()
        return {
            "response": FALLBACK_RESPONSE,
            "sources": []
        }


async def generate_rag_response(question: str, context: str) -> str:
    """
    Generate a response using LLM with RAG context.
    """
    try:
        from app.services.llm.ai_service import get_http_client
        import os
        
        ollama_url = os.environ.get('OLLAMA_URL', 'http://localhost:11434')
        
        system_prompt = f"""You are a helpful customer support assistant for the Glam Pro beauty app.

Use the following documentation to answer the user's question accurately and helpfully.
If the documentation doesn't contain the answer, say so politely and suggest contacting support.

DOCUMENTATION:
{context}

INSTRUCTIONS:
- Answer based on the documentation above
- Be concise but complete
- Use bullet points for steps
- Be friendly and professional
- If unsure, recommend contacting support@glampro.com"""

        client = get_http_client()
        
        payload = {
            "model": "mistral",
            "prompt": f"{system_prompt}\n\nUser Question: {question}\n\nAnswer:",
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 400
            }
        }
        
        response = await client.post(f"{ollama_url}/api/generate", json=payload)
        
        if response.status_code == 200:
            result = response.json()
            return result.get("response", "").strip()
        else:
            logger.error(f"Ollama error: {response.status_code}")
            return FALLBACK_RESPONSE
            
    except Exception as e:
        logger.error(f"LLM generation error: {e}")
        return FALLBACK_RESPONSE


async def load_knowledge_base() -> bool:
    """
    Load app support documents into the vector store.
    """
    try:
        from app.knowledge.vector_store import get_vector_store
        from app.knowledge.documents import get_all_documents
        
        vector_store = get_vector_store()
        documents = get_all_documents()
        
        logger.info(f"Loading {len(documents)} documents into vector store...")
        
        success = vector_store.add_documents(documents)
        
        if success:
            logger.info(f"✓ Knowledge base loaded: {vector_store.count()} documents")
        
        return success
        
    except Exception as e:
        logger.error(f"Failed to load knowledge base: {e}")
        return False


def get_app_support_response(message: str) -> str:
    """
    Synchronous wrapper - returns fallback.
    For async RAG, use get_app_support_response_with_rag.
    """
    return FALLBACK_RESPONSE
