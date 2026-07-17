"""
Voice REST API (non-WebSocket).
Upload audio for transcription or translation.
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional

from services.voice_service import voice_service

router = APIRouter()


@router.post("/transcribe")
async def transcribe_audio(audio: UploadFile = File(...), language: Optional[str] = Form(None)):
    """Transcribe an uploaded audio file."""
    audio_bytes = await audio.read()
    result = await voice_service.transcribe(audio_bytes, language=language)
    return result


@router.post("/translate")
async def translate_audio(
    audio: UploadFile = File(...),
    target_language: str = Form("en"),
):
    """Translate speech while preserving voice characteristics."""
    audio_bytes = await audio.read()
    translated_audio = await voice_service.translate_speech(audio_bytes, target_language)
    from fastapi.responses import Response
    return Response(content=translated_audio, media_type="audio/mpeg")


@router.post("/synthesize")
async def synthesize_speech(text: str = Form(...), voice_id: Optional[str] = Form(None)):
    """Convert text to speech."""
    audio_bytes = await voice_service.synthesize(text, voice_id=voice_id)
    from fastapi.responses import Response
    return Response(content=audio_bytes, media_type="audio/mpeg")
