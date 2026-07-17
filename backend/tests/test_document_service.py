"""
Tests for Document Service.
"""
import pytest
import tempfile
import os
from services.document_service import DocumentService


@pytest.mark.asyncio
async def test_read_txt():
    svc = DocumentService()
    with tempfile.NamedTemporaryFile(suffix=".txt", mode="w", delete=False, encoding="utf-8") as f:
        f.write("Hello Jarvis!")
        path = f.name
    try:
        text = await svc.read(path)
        assert "Hello Jarvis!" in text
    finally:
        os.unlink(path)


@pytest.mark.asyncio
async def test_unsupported_format():
    svc = DocumentService()
    with pytest.raises(ValueError, match="Unsupported"):
        await svc.read("file.mp3")
