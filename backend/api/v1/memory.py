"""
Memory API: Store and retrieve user memories.
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

from core.memory import memory_manager

router = APIRouter()


class MemoryStoreRequest(BaseModel):
    content: str
    memory_type: str = "conversation"
    metadata: Optional[dict] = None


class MemorySearchRequest(BaseModel):
    query: str
    n_results: int = 5
    memory_type: Optional[str] = None


@router.post("/store")
async def store_memory(request: MemoryStoreRequest):
    """Store a memory entry."""
    memory_id = await memory_manager.store(
        content=request.content,
        metadata=request.metadata,
        memory_type=request.memory_type,
    )
    return {"id": memory_id, "status": "stored"}


@router.post("/search")
async def search_memory(request: MemorySearchRequest):
    """Semantic search over stored memories."""
    results = await memory_manager.search(
        query=request.query,
        n_results=request.n_results,
        memory_type=request.memory_type,
    )
    return {"results": results}
