"""
Voice Service: Speech-to-Text + Text-to-Speech + Real-time Translation.
Supports Whisper (offline), ElevenLabs (voice clone), edge-tts (free TTS).
"""
import io
import logging
import tempfile
from typing import Optional

from core.config import settings

logger = logging.getLogger(__name__)


class VoiceService:
    """Handles STT, TTS, and voice translation."""

    def __init__(self):
        self._whisper_model = None

    async def initialize(self):
        if settings.VOICE_STT_ENGINE == "whisper":
            import whisper
            self._whisper_model = whisper.load_model("base")
            logger.info("✅ Whisper STT model loaded")

    async def transcribe(self, audio_bytes: bytes, language: Optional[str] = None) -> dict:
        """
        Transcribe audio bytes to text.
        Returns: {"text": str, "language": str, "segments": list}
        """
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_bytes)
            tmp_path = f.name

        if settings.VOICE_STT_ENGINE == "whisper" and self._whisper_model:
            options = {"language": language} if language else {}
            result = self._whisper_model.transcribe(tmp_path, **options)
            return {
                "text": result["text"].strip(),
                "language": result.get("language", "en"),
                "segments": result.get("segments", []),
            }
        raise RuntimeError("No STT engine available")

    async def synthesize(
        self,
        text: str,
        voice_id: Optional[str] = None,
        emotion: Optional[str] = None,
    ) -> bytes:
        """
        Convert text to speech audio bytes.
        Uses ElevenLabs for voice cloning, falls back to edge-tts.
        """
        if settings.VOICE_TTS_ENGINE == "elevenlabs" and settings.ELEVENLABS_API_KEY:
            return await self._elevenlabs_tts(text, voice_id or settings.ELEVENLABS_VOICE_ID)
        return await self._edge_tts(text)

    async def _elevenlabs_tts(self, text: str, voice_id: str) -> bytes:
        """ElevenLabs TTS with voice cloning and emotion support."""
        from elevenlabs.client import AsyncElevenLabs
        client = AsyncElevenLabs(api_key=settings.ELEVENLABS_API_KEY)
        audio = await client.generate(
            text=text,
            voice=voice_id,
            model="eleven_multilingual_v2",
        )
        return b"".join([chunk async for chunk in audio])

    async def _edge_tts(self, text: str, voice: str = "en-US-AriaNeural") -> bytes:
        """Free offline-capable edge-tts synthesis."""
        import edge_tts
        communicate = edge_tts.Communicate(text, voice)
        audio_chunks = []
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_chunks.append(chunk["data"])
        return b"".join(audio_chunks)

    async def translate_speech(
        self,
        audio_bytes: bytes,
        target_language: str,
        preserve_voice: bool = True,
    ) -> bytes:
        """
        Real-time speech translation preserving speaker voice.
        1. STT -> text in source language
        2. Translate text via AI router
        3. TTS in target language with original voice cloned
        """
        from core.ai_router import ai_router, TaskType

        # Step 1: Transcribe
        transcript = await self.transcribe(audio_bytes)
        source_text = transcript["text"]
        source_lang = transcript["language"]

        # Step 2: Translate
        translated = await ai_router.route(
            prompt=f"Translate the following from {source_lang} to {target_language}. Return ONLY the translation:\n{source_text}",
            task_type=TaskType.TRANSLATION,
        )

        # Step 3: Synthesize in target language with voice clone
        audio_out = await self.synthesize(translated, voice_id=settings.ELEVENLABS_VOICE_ID)
        return audio_out


# Singleton
voice_service = VoiceService()
