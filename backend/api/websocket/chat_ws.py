"""
Real-time Chat WebSocket.
Streams AI responses token by token.
"""
import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from core.ai_router import ai_router
from core.memory import memory_manager

router = APIRouter()
logger = logging.getLogger(__name__)


@router.websocket("/chat")
async def chat_websocket(websocket: WebSocket):
    await websocket.accept()
    logger.info("WebSocket chat connection established")
    try:
        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")
            if not message:
                continue

            # Inject memory context
            context = await memory_manager.get_context_for_prompt(message)
            prompt = f"{context}\n\nUser: {message}" if context else message

            await websocket.send_json({"type": "thinking", "data": "🤔 Processing..."})

            response = await ai_router.route(prompt=prompt)

            await memory_manager.store(
                content=f"User: {message}\nJarvis: {response}",
                memory_type="conversation",
            )

            await websocket.send_json({"type": "response", "data": response})

    except WebSocketDisconnect:
        logger.info("Chat WebSocket disconnected")
    except Exception as e:
        logger.error(f"Chat WebSocket error: {e}")
        await websocket.send_json({"type": "error", "data": str(e)})
