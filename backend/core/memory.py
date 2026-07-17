"""
Persistent Memory Manager.
Combines PostgreSQL (structured data) + ChromaDB (semantic search)
for long-term contextual memory.
"""
import logging
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any

import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer

from core.config import settings

logger = logging.getLogger(__name__)


class MemoryManager:
    """Handles storing and retrieving conversation memory and user preferences."""

    def __init__(self):
        self._chroma_client: Optional[chromadb.AsyncHttpClient] = None
        self._collection = None
        self._encoder = SentenceTransformer("all-MiniLM-L6-v2")

    async def initialize(self):
        self._chroma_client = chromadb.AsyncHttpClient(
            host=settings.CHROMA_HOST,
            port=settings.CHROMA_PORT,
        )
        self._collection = await self._chroma_client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info("✅ Memory manager initialized")

    async def store(
        self,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        memory_type: str = "conversation",
    ) -> str:
        """Store a memory entry with semantic embedding."""
        memory_id = str(uuid.uuid4())
        embedding = self._encoder.encode(content).tolist()
        meta = {
            "type": memory_type,
            "timestamp": datetime.utcnow().isoformat(),
            **(metadata or {}),
        }
        await self._collection.add(
            ids=[memory_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[meta],
        )
        return memory_id

    async def search(
        self,
        query: str,
        n_results: int = 5,
        memory_type: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Semantic search over stored memories."""
        embedding = self._encoder.encode(query).tolist()
        where = {"type": memory_type} if memory_type else None
        results = await self._collection.query(
            query_embeddings=[embedding],
            n_results=n_results,
            where=where,
        )
        memories = []
        for i, doc in enumerate(results["documents"][0]):
            memories.append({
                "id": results["ids"][0][i],
                "content": doc,
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
            })
        return memories

    async def store_preference(self, key: str, value: Any):
        """Store a user preference."""
        await self.store(
            content=f"User preference: {key} = {value}",
            metadata={"key": key, "value": str(value)},
            memory_type="preference",
        )

    async def get_context_for_prompt(self, prompt: str, n: int = 3) -> str:
        """Retrieve relevant past memories to inject as context."""
        memories = await self.search(prompt, n_results=n)
        if not memories:
            return ""
        context_lines = [f"- {m['content']}" for m in memories]
        return "Relevant context from memory:\n" + "\n".join(context_lines)


# Singleton
memory_manager = MemoryManager()
