"""
Chat API Endpoint.
Handles text-based interactions with memory injection and model routing.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from core.ai_router import ai_router, TaskType
from core.memory import memory_manager

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    task_type: Optional[TaskType] = None
    force_provider: Optional[str] = None
    include_memory: bool = True


class ChatResponse(BaseModel):
    response: str
    provider_used: str
    task_type: str


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a message to Jarvis and receive an AI-powered response."""
    prompt = request.message

    if request.include_memory:
        context = await memory_manager.get_context_for_prompt(prompt)
        if context:
            prompt = f"{context}\n\nUser: {prompt}"

    task = request.task_type or ai_router.detect_task_type(prompt)

    try:
        response = await ai_router.route(
            prompt=prompt,
            task_type=task,
        )
        # Store this exchange in memory
        await memory_manager.store(
            content=f"User asked: {request.message}\nJarvis replied: {response}",
            memory_type="conversation",
        )
        return ChatResponse(
            response=response,
            provider_used="auto",
            task_type=task.value,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
