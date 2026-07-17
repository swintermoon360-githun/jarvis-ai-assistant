"""
Computer Vision Service.
Screenshot capture, OCR, screen content understanding,
and image generation.
"""
import base64
import logging
from typing import Optional

from core.config import settings

logger = logging.getLogger(__name__)


class VisionService:
    """Screen capture, OCR, visual understanding, and image generation."""

    async def capture_screen(self, region: Optional[tuple] = None) -> bytes:
        """Capture full screen or a region. Returns PNG bytes."""
        import mss
        import mss.tools
        with mss.mss() as sct:
            monitor = sct.monitors[1] if not region else {
                "top": region[1], "left": region[0],
                "width": region[2], "height": region[3]
            }
            screenshot = sct.grab(monitor)
            return mss.tools.to_png(screenshot.rgb, screenshot.size)

    async def understand_screen(self, question: str = "What is on the screen?") -> str:
        """
        Capture screen and ask a vision model to describe/answer questions about it.
        """
        from core.ai_router import ai_router, TaskType
        import openai

        png_bytes = await self.capture_screen()
        b64 = base64.b64encode(png_bytes).decode()

        if settings.OPENAI_API_KEY:
            client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            resp = await client.chat.completions.create(
                model="gpt-4o",
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": question},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                    ],
                }],
            )
            return resp.choices[0].message.content

        # Fallback: Ollama LLaVA
        import httpx
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": settings.OLLAMA_VISION_MODEL,
                    "prompt": question,
                    "images": [b64],
                    "stream": False,
                },
            )
            return resp.json()["response"]

    async def extract_text(self, image_bytes: bytes) -> str:
        """OCR: Extract text from image bytes using pytesseract."""
        from PIL import Image
        import pytesseract
        import io
        img = Image.open(io.BytesIO(image_bytes))
        return pytesseract.image_to_string(img)

    async def generate_image(self, prompt: str, size: str = "1024x1024") -> bytes:
        """Generate an image using DALL-E 3."""
        import openai
        import httpx
        client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        resp = await client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size=size,
            response_format="b64_json",
        )
        return base64.b64decode(resp.data[0].b64_json)

    async def edit_image(self, image_bytes: bytes, instruction: str) -> bytes:
        """Edit an image using GPT-Image-1."""
        import openai
        client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        resp = await client.images.edit(
            model="gpt-image-1",
            image=image_bytes,
            prompt=instruction,
            response_format="b64_json",
        )
        return base64.b64decode(resp.data[0].b64_json)


vision_service = VisionService()
