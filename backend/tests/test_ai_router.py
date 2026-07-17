"""
Tests for AI Router.
"""
import pytest
from unittest.mock import AsyncMock, patch
from core.ai_router import AIRouter, TaskType


@pytest.mark.asyncio
async def test_detect_task_type_code():
    router = AIRouter()
    task = router.detect_task_type("Write a Python function to sort a list")
    assert task == TaskType.CODE_GENERATION


@pytest.mark.asyncio
async def test_detect_task_type_debug():
    router = AIRouter()
    task = router.detect_task_type("Fix this traceback: AttributeError")
    assert task == TaskType.CODE_DEBUG


@pytest.mark.asyncio
async def test_detect_task_type_translation():
    router = AIRouter()
    task = router.detect_task_type("Translate this to French")
    assert task == TaskType.TRANSLATION


@pytest.mark.asyncio
async def test_detect_task_type_general():
    router = AIRouter()
    task = router.detect_task_type("What is the weather today?")
    assert task == TaskType.GENERAL_CHAT
