"""
Glam Pro AI Beauty Chatbot - FastAPI Application

ARCHITECTURE:
- Pure AI/LLM service
- NO database access
- NO Django imports
- Fetches config from Django via HTTP

This is the main entry point for the AI service.
"""

import logging
import os
from pathlib import Path
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.chat import router as chat_router
from app.services.llm.ai_service import close_http_client, warmup_ollama
from app.config_client import get_config_client
from app.utils.concurrency import initialize_llm_semaphore
from app.services.rag_pipeline.vector_store import initialize_vector_store

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager.
    
    Startup:
    - Initialize config client
    - Warm up Ollama LLM
    - Pre-fetch concerns and products
    
    Shutdown:
    - Close HTTP clients
    """
    logger.info("=" * 60)
    logger.info("GLAM PRO AI SERVICE - STARTING")
    logger.info("=" * 60)
    
    # Startup
    try:
        # Initialize LLM concurrency semaphore
        await initialize_llm_semaphore(max_concurrent=4)
        
        # Initialize config client
        config_client = get_config_client()
        logger.info(f"Config client initialized (Django URL: {config_client.django_url})")
        
        # Pre-fetch config from Django
        concerns = await config_client.get_concerns()
        products = await config_client.get_products()
        logger.info(f"Pre-fetched {len(concerns)} concerns and {len(products)} products")
        
        # Initialize vector store for app support
        force_rebuild = os.getenv("REBUILD_VECTOR_STORE", "false").lower() == "true"
        vector_status = initialize_vector_store(force_rebuild=force_rebuild)
        logger.info(f"Vector store: {vector_status['message']} ({vector_status['total_chunks']} chunks)")
        
        # Warm up Ollama
        ollama_ready = await warmup_ollama()
        if ollama_ready:
            logger.info("✓ Ollama LLM ready")
        else:
            logger.warning("⚠ Ollama LLM not available - AI features may be limited")
        
        logger.info("=" * 60)
        logger.info("GLAM PRO AI SERVICE - READY")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Startup error: {str(e)}")
        # Don't raise - allow service to start even with errors
    
    yield  # Application runs here
    
    # Shutdown
    logger.info("Shutting down AI service...")
    await close_http_client()
    logger.info("AI service shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="Glam Pro AI Service",
    description="AI-powered beauty advice chatbot using local Ollama LLM",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware - Must be added FIRST so it wraps everything
logger.info("🔧 CONFIGURING CORS FOR:")
logger.info("   - http://localhost:4200")
logger.info("   - http://127.0.0.1:4200")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",
        "http://127.0.0.1:4200",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Request logging middleware - Added AFTER CORS so it runs inside CORS wrapper
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"🔵 INCOMING REQUEST: {request.method} {request.url}")
    logger.info(f"   Origin: {request.headers.get('origin', 'NO ORIGIN HEADER')}")
    logger.info(f"   Host: {request.headers.get('host', 'NO HOST')}")
    
    try:
        response = await call_next(request)
        logger.info(f"✅ RESPONSE: {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"❌ UNHANDLED EXCEPTION: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        # Return a proper JSON response so CORS headers can be added
        return JSONResponse(
            status_code=500,
            content={"detail": f"Internal server error: {str(e)}"},
            headers={
                "Access-Control-Allow-Origin": request.headers.get('origin', '*'),
                "Access-Control-Allow-Credentials": "true"
            }
        )


# Global exception handler to ensure CORS headers on all errors
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"❌ GLOBAL EXCEPTION: {type(exc).__name__}: {str(exc)}")
    import traceback
    traceback.print_exc()
    origin = request.headers.get('origin', '*')
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"},
        headers={
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Credentials": "true"
        }
    )


# Include routers
app.include_router(chat_router)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with service information."""
    return {
        "service": "Glam Pro AI Service",
        "version": "1.0.0",
        "endpoints": {
            "chat": "/api/chat",
            "health": "/api/health"
        },
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.environ.get("PORT", 8000))
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )
