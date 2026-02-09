# Glam Pro AI Service

AI-powered beauty chatbot service built with FastAPI, Ollama, and ChromaDB.

## 📁 Project Structure

```
ai-service/
├── app/                          # Main application code
│   ├── api/                      # API endpoints
│   │   └── chat.py              # Chat endpoint handler
│   │
│   ├── core/                     # Core business logic
│   │   ├── intent_classifier.py # Intent classification
│   │   └── intent_router.py     # Intent routing logic
│   │
│   ├── handlers/                 # Request handlers
│   │   └── app_support_handler.py  # App support Q&A
│   │
│   ├── services/                 # Service layer (organized by feature)
│   │   ├── llm/                 # LLM/AI services
│   │   │   └── ai_service.py    # Ollama LLM integration
│   │   │
│   │   └── rag_pipeline/        # RAG (Retrieval-Augmented Generation)
│   │       ├── knowledge_loader.py      # Load knowledge documents
│   │       ├── knowledge_chunker.py     # Split docs into chunks
│   │       ├── embedding_service.py     # Generate embeddings
│   │       ├── vector_store.py          # ChromaDB vector store
│   │       └── page_index_router.py     # Route to knowledge files
│   │
│   ├── knowledge/                # Knowledge base documents
│   │   └── [markdown files]
│   │
│   ├── sponsorship/              # Product sponsorship engine
│   │   └── sponsor_engine.py
│   │
│   ├── models/                   # Pydantic models
│   │   ├── chat_request.py
│   │   └── chat_response.py
│   │
│   ├── utils/                    # Utilities
│   │   ├── concurrency.py       # LLM concurrency control
│   │   └── logging_utils.py     # Logging helpers
│   │
│   ├── config_client.py          # Fetch config from Django
│   └── main.py                   # FastAPI app entry point
│
├── tests/                        # Test files
│   ├── test_ai_service.py
│   ├── test_embedding_service.py
│   ├── test_knowledge_chunker.py
│   ├── test_knowledge_loader.py
│   └── test_vector_store.py
│
├── scripts/                      # Utility scripts
│   └── build_vector_store.py    # Build/rebuild vector store
│
├── docs/                         # Documentation
│   └── STEP_4_EMBEDDING_COMPLETE.md
│
├── chroma_db/                    # ChromaDB vector database
├── knowledge/                    # Knowledge base documents
├── .env                          # Environment variables
├── requirements.txt              # Python dependencies
└── Dockerfile                    # Docker configuration
```

## 🎯 Feature Organization

### LLM Services (`app/services/llm/`)
- **ai_service.py**: Ollama LLM integration for generating AI responses

### RAG Pipeline (`app/services/rag_pipeline/`)
Complete pipeline for retrieval-augmented generation:
1. **knowledge_loader.py**: Load markdown knowledge documents
2. **knowledge_chunker.py**: Split documents into overlapping chunks
3. **embedding_service.py**: Generate vector embeddings (sentence-transformers)
4. **vector_store.py**: ChromaDB vector store management
5. **page_index_router.py**: Keyword-based routing to knowledge files

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Ollama running locally (port 11434)
- Django backend running (port 8000)

### Installation
```bash
pip install -r requirements.txt
```

### Environment Variables
Create `.env` file:
```env
DJANGO_URL=http://127.0.0.1:8000
OLLAMA_URL=http://localhost:11434
CONFIG_CACHE_TTL=300
CORS_ORIGINS=http://localhost:4200,http://127.0.0.1:4200
```

### Run Development Server
```bash
uvicorn app.main:app --reload --port 8001
```

### Build Vector Store
```bash
python scripts/build_vector_store.py
```

### Run Tests
```bash
pytest tests/
```

## 🏗️ Architecture

**Microservice Design:**
- ✅ Independent from Django (HTTP-only communication)
- ✅ No database access
- ✅ Fetches configuration from Django API
- ✅ Stateless service (can scale horizontally)

**Intent-Based Routing:**
1. User sends message
2. Intent classifier determines intent (beauty_advice, app_support, out_of_scope)
3. Intent router delegates to appropriate handler
4. Response returned with optional sponsored products

## 📊 Tech Stack

- **FastAPI**: Web framework
- **Ollama**: Local LLM (Mistral 7B)
- **ChromaDB**: Vector database
- **Sentence Transformers**: Embeddings
- **HTTPX**: Async HTTP client
- **Pydantic**: Data validation

## 🔗 Related Services

- **Django Backend**: Business data (port 8000)
- **Angular Frontend**: User interface (port 4200)
