"""Завантаження конфігурації зі змінних середовища."""

import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN: str | None = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY: str | None = os.getenv("GEMINI_API_KEY")

# Модель за замовчуванням (можна змінити у .env)
DEFAULT_MODEL: str = os.getenv("DEFAULT_MODEL", "gemini-2.5-flash")

# Версія системного промпта: 1 — лаконічний, 2 — тепліший тон
PROMPT_VERSION: str = os.getenv("PROMPT_VERSION", "2")

def require_telegram_token() -> str:
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_BOT_TOKEN.strip():
        raise SystemExit("Встановіть TELEGRAM_BOT_TOKEN у .env")
    return TELEGRAM_BOT_TOKEN.strip()

def require_gemini_key() -> str:
    if not GEMINI_API_KEY or not GEMINI_API_KEY.strip():
        raise SystemExit("Встановіть GEMINI_API_KEY у .env")
    return GEMINI_API_KEY.strip()