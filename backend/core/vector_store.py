"""
ChromaDB Vector Store Initialization.
"""
from core.memory import memory_manager


async def init_chroma():
    await memory_manager.initialize()
