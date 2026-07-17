"""
Document API: Upload and analyze documents.
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
import tempfile
import os
from pathlib import Path

from services.document_service import document_service

router = APIRouter()

SUPPORTED_EXTS = {".pdf", ".docx", ".xlsx", ".xls", ".pptx", ".txt"}


@router.post("/read")
async def read_document(file: UploadFile = File(...)):
    """Extract text from an uploaded document."""
    ext = Path(file.filename).suffix.lower()
    if ext not in SUPPORTED_EXTS:
        raise HTTPException(400, f"Unsupported format: {ext}")
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        text = await document_service.read(tmp_path)
        return {"text": text, "filename": file.filename}
    finally:
        os.unlink(tmp_path)


@router.post("/summarize")
async def summarize_document(file: UploadFile = File(...), max_length: int = Form(500)):
    """Summarize an uploaded document."""
    ext = Path(file.filename).suffix.lower()
    if ext not in SUPPORTED_EXTS:
        raise HTTPException(400, f"Unsupported format: {ext}")
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        summary = await document_service.summarize(tmp_path, max_length=max_length)
        return {"summary": summary, "filename": file.filename}
    finally:
        os.unlink(tmp_path)
