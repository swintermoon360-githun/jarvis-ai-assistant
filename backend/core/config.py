"""
Centralized configuration management using Pydantic Settings.
"""
from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    APP_NAME: str = "Jarvis"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "change-me"
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://jarvis:change_me@localhost:5432/jarvis_db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # ChromaDB
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8001
    CHROMA_COLLECTION: str = "jarvis_memory"

    # Ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_DEFAULT_MODEL: str = "llama3.2"
    OLLAMA_VISION_MODEL: str = "llava"

    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_DEFAULT_MODEL: str = "gpt-4o"

    # Anthropic
    ANTHROPIC_API_KEY: Optional[str] = None
    CLAUDE_DEFAULT_MODEL: str = "claude-3-5-sonnet-20241022"

    # Google Gemini
    GOOGLE_API_KEY: Optional[str] = None
    GEMINI_DEFAULT_MODEL: str = "gemini-1.5-pro"

    # Voice
    VOICE_STT_ENGINE: str = "whisper"
    VOICE_TTS_ENGINE: str = "edge_tts"
    ELEVENLABS_API_KEY: Optional[str] = None
    ELEVENLABS_VOICE_ID: Optional[str] = None

    # Web Search
    SERPAPI_KEY: Optional[str] = None
    BRAVE_SEARCH_API_KEY: Optional[str] = None
    TAVILY_API_KEY: Optional[str] = None

    # JWT
    JWT_SECRET: str = "change-me-jwt"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080

    # Features
    ENABLE_SCREEN_CAPTURE: bool = True
    ENABLE_DESKTOP_AUTOMATION: bool = True
    REQUIRE_CONFIRMATION_FOR_SENSITIVE: bool = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
