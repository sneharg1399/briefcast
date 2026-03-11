from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional
from pathlib import Path

# .env lives one level above backend/
_ENV_FILE = str(Path(__file__).parent.parent / ".env")


class Settings(BaseSettings):
    # ── App ──────────────────────────────────────────────────────────────
    app_name: str = "Briefcast"
    debug: bool = False
    secret_key: str = "change-me-in-production"

    # ── OpenClaw Gateway (local daemon) ──────────────────────────────────
    # Run: npm install -g openclaw@latest && openclaw onboard --install-daemon
    # Docs: https://docs.openclaw.ai
    openclaw_session: str = "briefcast"  # session name in OpenClaw (optional)

    # ── Brief Mode ────────────────────────────────────────────────────────
    # "openclaw" → route through OpenClaw Gateway (persistent memory,
    #              multi-channel delivery handled by OpenClaw)
    # "direct"   → call LLM API directly (stateless, Briefcast delivers
    #              to Telegram itself via telegram_service)
    # Set both up to compare quality, latency, and context continuity.
    brief_mode: str = "openclaw"

    # ── Direct LLM (for comparison / fallback) ────────────────────────────
    # Provide an API key from OpenAI, Anthropic, or any compatible provider.
    # Ollama (free, local): set base_url=http://localhost:11434/v1, api_key=ollama
    direct_llm_api_key: str = ""
    direct_llm_base_url: str = "https://api.openai.com/v1"
    direct_llm_model: str = "gpt-4o-mini"

    # ── Weather (OpenWeatherMap) ──────────────────────────────────────────
    openweather_api_key: str = ""
    default_city: str = "New York"
    default_latitude: float = 40.7128
    default_longitude: float = -74.0060
    weather_units: str = "metric"       # metric | imperial

    # ── News (NewsAPI) ────────────────────────────────────────────────────
    news_api_key: str = ""
    news_country: str = "us"
    news_max_articles: int = 5

    # ── Google Calendar ───────────────────────────────────────────────────
    google_credentials_file: str = "credentials.json"  # OAuth2 creds file
    google_token_file: str = "token.json"
    calendar_max_events: int = 5

    # ── Telegram ──────────────────────────────────────────────────────────
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""          # your personal or group chat ID

    # ── Scheduler ─────────────────────────────────────────────────────────
    brief_hour: int = 6                 # 6:30 AM
    brief_minute: int = 30
    brief_timezone: str = "America/New_York"

    # ── Database ──────────────────────────────────────────────────────────
    database_url: str = "sqlite+aiosqlite:///./briefcast.db"

    class Config:
        env_file = _ENV_FILE
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
