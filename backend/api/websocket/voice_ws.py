"""
Real-time Voice WebSocket.
Receives audio chunks, returns transcription + AI response audio.
"""
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from services.voice_service import voice_service
from core.ai_router import ai_router
from core.memory import memory_manager

router = APIRouter()
logger = logging.getLogger(__name__)


@router.websocket("/voice")
async def voice_websocket(websocket: WebSocket):
    await websocket.accept()
    logger.info("Voice WebSocket connected")
    try:
        while True:
            # Receive raw audio bytes
            audio_bytes = await websocket.receive_bytes()

            # STT
            transcript = await voice_service.transcribe(audio_bytes)
            text = transcript["text"]
            await websocket.send_json({"type": "transcript", "data": text})

            # Get AI response
            context = await memory_manager.get_context_for_prompt(text)
            prompt = f"{context}\n\nUser: {text}" if context else text
            response_text = await ai_router.route(prompt=prompt)
            await websocket.send_json({"type": "response_text", "data": response_text})

            # TTS
            audio_response = await voice_service.synthesize(response_text)
            await websocket.send_bytes(audio_response)

            # Store to memory
            await memory_manager.store(
                content=f"Voice - User: {text}\nJarvis: {response_text}",
                memory_type="voice_conversation",
            )

    except WebSocketDisconnect:
        logger.info("Voice WebSocket disconnected")
    except Exception as e:
        logger.error(f"Voice WebSocket error: {e}")
        await websocket.send_json({"type": "error", "data": str(e)})
