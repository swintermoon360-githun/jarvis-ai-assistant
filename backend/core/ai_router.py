"""
Intelligent AI Model Router.
Automatically selects the best model based on task type,
availability, cost, and performance characteristics.
"""
import logging
from enum import Enum
from typing import Optional, Dict, Any, AsyncGenerator

from core.config import settings

logger = logging.getLogger(__name__)


class TaskType(str, Enum):
    GENERAL_CHAT = "general_chat"
    CODE_GENERATION = "code_generation"
    CODE_DEBUG = "code_debug"
    VISION = "vision"
    LONG_CONTEXT = "long_context"
    FAST_RESPONSE = "fast_response"
    REASONING = "reasoning"
    CREATIVE = "creative"
    DOCUMENT_ANALYSIS = "document_analysis"
    WEB_SEARCH = "web_search"
    TRANSLATION = "translation"
    VOICE = "voice"


class ModelProvider(str, Enum):
    OLLAMA = "ollama"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"


# Task-to-model routing table
TASK_ROUTING: Dict[TaskType, list] = {
    TaskType.CODE_GENERATION:   [ModelProvider.ANTHROPIC, ModelProvider.OPENAI, ModelProvider.OLLAMA],
    TaskType.CODE_DEBUG:        [ModelProvider.ANTHROPIC, ModelProvider.OPENAI, ModelProvider.OLLAMA],
    TaskType.VISION:            [ModelProvider.OPENAI, ModelProvider.GEMINI, ModelProvider.OLLAMA],
    TaskType.LONG_CONTEXT:      [ModelProvider.GEMINI, ModelProvider.ANTHROPIC, ModelProvider.OPENAI],
    TaskType.FAST_RESPONSE:     [ModelProvider.OLLAMA, ModelProvider.OPENAI, ModelProvider.ANTHROPIC],
    TaskType.REASONING:         [ModelProvider.OPENAI, ModelProvider.ANTHROPIC, ModelProvider.GEMINI],
    TaskType.CREATIVE:          [ModelProvider.ANTHROPIC, ModelProvider.OPENAI, ModelProvider.OLLAMA],
    TaskType.DOCUMENT_ANALYSIS: [ModelProvider.ANTHROPIC, ModelProvider.GEMINI, ModelProvider.OPENAI],
    TaskType.TRANSLATION:       [ModelProvider.OPENAI, ModelProvider.GEMINI, ModelProvider.OLLAMA],
    TaskType.GENERAL_CHAT:      [ModelProvider.OLLAMA, ModelProvider.OPENAI, ModelProvider.ANTHROPIC],
}


class AIRouter:
    """Routes tasks to the optimal AI model with fallback support."""

    def __init__(self):
        self._available_providers: Dict[ModelProvider, bool] = {}
        self._openai_client = None
        self._anthropic_client = None
        self._gemini_client = None

    async def initialize(self):
        """Check and initialize all available providers."""
        self._available_providers[ModelProvider.OLLAMA] = await self._check_ollama()

        if settings.OPENAI_API_KEY:
            import openai
            self._openai_client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            self._available_providers[ModelProvider.OPENAI] = True

        if settings.ANTHROPIC_API_KEY:
            import anthropic
            self._anthropic_client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
            self._available_providers[ModelProvider.ANTHROPIC] = True

        if settings.GOOGLE_API_KEY:
            import google.generativeai as genai
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            self._available_providers[ModelProvider.GEMINI] = True

        logger.info(f"Available providers: {[k for k, v in self._available_providers.items() if v]}")

    async def _check_ollama(self) -> bool:
        try:
            import httpx
            async with httpx.AsyncClient(timeout=3) as client:
                r = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
                return r.status_code == 200
        except Exception:
            return False

    def detect_task_type(self, prompt: str, context: Optional[Dict] = None) -> TaskType:
        """Heuristic task detection from prompt content."""
        p = prompt.lower()
        if any(k in p for k in ["def ", "function", "class ", "import ", "```python", "write code", "implement"]):
            return TaskType.CODE_GENERATION
        if any(k in p for k in ["debug", "error", "fix", "traceback", "exception"]):
            return TaskType.CODE_DEBUG
        if context and context.get("has_image"):
            return TaskType.VISION
        if any(k in p for k in ["translate", "translation", "in spanish", "in french", "in hindi"]):
            return TaskType.TRANSLATION
        if any(k in p for k in ["analyze document", "summarize pdf", "read this file"]):
            return TaskType.DOCUMENT_ANALYSIS
        if any(k in p for k in ["step by step", "reason through", "think carefully"]):
            return TaskType.REASONING
        if len(prompt) > 8000:
            return TaskType.LONG_CONTEXT
        return TaskType.GENERAL_CHAT

    async def route(
        self,
        prompt: str,
        task_type: Optional[TaskType] = None,
        context: Optional[Dict] = None,
        stream: bool = False,
        force_provider: Optional[ModelProvider] = None,
    ) -> Any:
        """Route a prompt to the best available model."""
        if task_type is None:
            task_type = self.detect_task_type(prompt, context)

        if force_provider:
            providers = [force_provider]
        else:
            providers = TASK_ROUTING.get(task_type, [ModelProvider.OLLAMA])

        for provider in providers:
            if self._available_providers.get(provider):
                try:
                    logger.info(f"Routing task '{task_type}' to provider '{provider}'")
                    return await self._call_provider(provider, prompt, context, stream)
                except Exception as e:
                    logger.warning(f"Provider {provider} failed: {e}. Trying next...")

        raise RuntimeError("All AI providers are unavailable.")

    async def _call_provider(
        self, provider: ModelProvider, prompt: str, context: Optional[Dict], stream: bool
    ) -> Any:
        """Dispatch to the appropriate provider client."""
        messages = [{"role": "user", "content": prompt}]
        if context and context.get("system_prompt"):
            messages.insert(0, {"role": "system", "content": context["system_prompt"]})

        if provider == ModelProvider.OPENAI:
            resp = await self._openai_client.chat.completions.create(
                model=settings.OPENAI_DEFAULT_MODEL,
                messages=messages,
                stream=stream,
            )
            return resp.choices[0].message.content if not stream else resp

        elif provider == ModelProvider.ANTHROPIC:
            resp = await self._anthropic_client.messages.create(
                model=settings.CLAUDE_DEFAULT_MODEL,
                max_tokens=4096,
                messages=messages,
            )
            return resp.content[0].text

        elif provider == ModelProvider.GEMINI:
            import google.generativeai as genai
            model = genai.GenerativeModel(settings.GEMINI_DEFAULT_MODEL)
            resp = await model.generate_content_async(prompt)
            return resp.text

        elif provider == ModelProvider.OLLAMA:
            import httpx
            async with httpx.AsyncClient(timeout=120) as client:
                resp = await client.post(
                    f"{settings.OLLAMA_BASE_URL}/api/generate",
                    json={"model": settings.OLLAMA_DEFAULT_MODEL, "prompt": prompt, "stream": False},
                )
                return resp.json()["response"]


# Singleton
ai_router = AIRouter()
