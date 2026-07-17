"""
Main API Router - groups all v1 endpoints.
"""
from fastapi import APIRouter
from api.v1 import chat, voice, vision, documents, automation, search, memory

api_router = APIRouter()
api_router.include_router(chat.router,       prefix="/chat",       tags=["Chat"])
api_router.include_router(voice.router,      prefix="/voice",      tags=["Voice"])
api_router.include_router(vision.router,     prefix="/vision",     tags=["Vision"])
api_router.include_router(documents.router,  prefix="/documents",  tags=["Documents"])
api_router.include_router(automation.router, prefix="/automation", tags=["Automation"])
api_router.include_router(search.router,     prefix="/search",     tags=["Search"])
api_router.include_router(memory.router,     prefix="/memory",     tags=["Memory"])
