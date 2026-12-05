import os
from dotenv import load_dotenv
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free").strip()
DB_PATH = os.getenv("DB_PATH", "ai914.sqlite3")
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "12"))
