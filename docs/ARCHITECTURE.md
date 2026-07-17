# Jarvis AI Assistant - Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     Flutter Frontend                             │
│         (Desktop: Windows/macOS/Linux | Mobile: iOS/Android)    │
└─────────────┬────────────────────────────────────┬─────────────┘
              │ REST API (HTTP)                     │ WebSocket
              ▼                                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FastAPI Backend (Python)                        │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │ Chat API │ │Voice API │ │Vision API│ │  Automation API  │   │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────────┬─────────┘   │
│       └────────────┴────────────┴─────────────────┘             │
│                           │                                      │
│                    ┌──────▼──────┐                               │
│                    │  AI Router  │  ← Task Detection             │
│                    └──────┬──────┘    & Model Selection          │
│           ┌───────────────┼───────────────┐                      │
│           ▼               ▼               ▼               ▼      │
│     ┌─────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐   │
│     │ Ollama  │   │  OpenAI  │   │  Claude  │   │  Gemini  │   │
│     │(Offline)│   │  GPT-4o  │   │ Sonnet   │   │   Pro    │   │
│     └─────────┘   └──────────┘   └──────────┘   └──────────┘   │
│                                                                   │
│  ┌──────────────┐  ┌────────────┐  ┌────────────┐               │
│  │MemoryManager │  │VoiceService│  │VisionSvc   │               │
│  │(ChromaDB+PG) │  │(Whisper+   │  │(mss+OCR+   │               │
│  │              │  │ ElevenLabs)│  │ DALL-E)    │               │
│  └──────────────┘  └────────────┘  └────────────┘               │
└─────────────────────────────────────────────────────────────────┘
              │                         │
    ┌─────────▼──────┐        ┌─────────▼──────────┐
    │   PostgreSQL   │        │      ChromaDB       │
    │ (Conversations │        │ (Semantic Memory /  │
    │  Preferences)  │        │  Vector Embeddings) │
    └────────────────┘        └────────────────────┘
              │
    ┌─────────▼──────┐
    │     Redis      │
    │  (Cache / Rate │
    │   Limiting)    │
    └────────────────┘
```

## AI Model Routing Logic

| Task Type          | Primary     | Fallback 1  | Fallback 2  |
|--------------------|-------------|-------------|-------------|
| Code Generation    | Claude      | OpenAI      | Ollama      |
| Code Debugging     | Claude      | OpenAI      | Ollama      |
| Vision/Screen      | GPT-4o      | Gemini      | LLaVA       |
| Long Context       | Gemini 1.5  | Claude      | OpenAI      |
| Fast Response      | Ollama      | OpenAI      | Claude      |
| Reasoning          | OpenAI o1   | Claude      | Gemini      |
| Creative Writing   | Claude      | OpenAI      | Ollama      |
| Translation        | OpenAI      | Gemini      | Ollama      |
| General Chat       | Ollama      | OpenAI      | Claude      |

## Key Design Principles

1. **Offline First** - Ollama runs locally; cloud AI only when needed or better.
2. **Privacy First** - Sensitive actions require explicit user confirmation.
3. **Modular** - Each service (voice, vision, documents, automation) is independent.
4. **Plugin Ready** - Drop a plugin file to extend any functionality.
5. **Memory Aware** - Every response is informed by relevant past context.

## Plugin Development

Implement `JarvisPlugin` from `backend/plugins/__init__.py`:

```python
from plugins import JarvisPlugin, plugin_manager

class WeatherPlugin(JarvisPlugin):
    name = "weather"
    description = "Get current weather"
    trigger_keywords = ["weather", "temperature", "forecast"]

    async def execute(self, input_data):
        # Your logic here
        return {"response": "It's sunny!"}

plugin_manager.register(WeatherPlugin())
```
