"""
Vision API: Screen capture, understanding, OCR, image generation.
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional

from services.vision_service import vision_service

router = APIRouter()


@router.get("/screen")
async def capture_screen():
    """Capture the current screen."""
    png = await vision_service.capture_screen()
    return Response(content=png, media_type="image/png")


@router.post("/understand")
async def understand_screen(question: str = Form("What is on the screen?")):
    """Ask a question about the current screen."""
    answer = await vision_service.understand_screen(question)
    return {"answer": answer}


@router.post("/ocr")
async def ocr_image(image: UploadFile = File(...)):
    """Extract text from an uploaded image."""
    image_bytes = await image.read()
    text = await vision_service.extract_text(image_bytes)
    return {"text": text}


class ImageGenerateRequest(BaseModel):
    prompt: str
    size: str = "1024x1024"


@router.post("/generate")
async def generate_image(request: ImageGenerateRequest):
    """Generate an image from a text prompt."""
    image_bytes = await vision_service.generate_image(request.prompt, request.size)
    return Response(content=image_bytes, media_type="image/png")
