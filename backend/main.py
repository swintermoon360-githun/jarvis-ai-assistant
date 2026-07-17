"""
Jarvis AI Assistant - FastAPI Backend Entry Point
"""
import asyncio
import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from core.config import settings
from core.database import init_db
from core.cache import init_redis
from core.vector_store import init_chroma
from api.v1.router import api_router
from api.websocket.voice_ws import voice_router
from api.websocket.chat_ws import chat_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    logger.info("🚀 Starting Jarvis AI Assistant...")
    await init_db()
    await init_redis()
    await init_chroma()
    logger.info("✅ Jarvis is ready.")
    yield
    logger.info("🛑 Shutting down Jarvis...")


app = FastAPI(
    title="Jarvis AI Assistant",
    description="Production-ready personal AI assistant API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# --- Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Routers ---
app.include_router(api_router, prefix="/api/v1")
app.include_router(voice_router, prefix="/ws")
app.include_router(chat_router, prefix="/ws")


@app.get("/health")
async def health_check():
    return {"status": "healthy", "assistant": "Jarvis", "version": "1.0.0"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        ws_ping_interval=30,
        ws_ping_timeout=10,
    )
