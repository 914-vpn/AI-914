import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")

# AI provider
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

# Default AI model
DEFAULT_MODEL = os.getenv(
    "DEFAULT_MODEL",
    "openrouter/free"
)

# Database
DATABASE_PATH = os.getenv(
    "DATABASE_PATH",
    "ai914.db"
)

# Bot information
BOT_NAME = "AI 914"
BOT_TAGLINE = "ALL AI. ONE PLACE."

# Limits
MAX_MESSAGE_LENGTH = 4000
REQUEST_TIMEOUT = 90

# Image settings
MAX_IMAGE_SIZE_MB = 10

# Available model providers
AI_PROVIDERS = {
    "openrouter": {
        "name": "OpenRouter",
        "api_key": OPENROUTER_API_KEY,
        "api_url": OPENROUTER_API_URL,
    }
}
