
import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()

OPENROUTER_API_KEY = os.getenv(
    "OPENROUTER_API_KEY", ""
).strip()

OPENROUTER_API_URL = (
    "https://openrouter.ai/api/v1/chat/completions"
)

DEFAULT_MODEL = os.getenv(
    "DEFAULT_MODEL",
    "chatgpt",
).strip()

DATABASE_PATH = os.getenv(
    "DATABASE_PATH",
    "ai914.db",
).strip()

IMAGE_API_KEY = os.getenv(
    "IMAGE_API_KEY",
    "",
).strip()

IMAGE_API_URL = os.getenv(
    "IMAGE_API_URL",
    "",
).strip()

BOT_NAME = "AI 914"
BOT_TAGLINE = "ALL AI. ONE PLACE."

MAX_MESSAGE_LENGTH = 4000
REQUEST_TIMEOUT = 90
MAX_IMAGE_SIZE_MB = 10

AI_PROVIDERS = {
    "openrouter": {
        "name": "OpenRouter",
        "api_key": OPENROUTER_API_KEY,
        "api_url": OPENROUTER_API_URL,
    }
}
