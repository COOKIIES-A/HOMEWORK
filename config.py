import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "").strip()

MAX_IMAGE_SIZE_MB = int(os.getenv("MAX_IMAGE_SIZE_MB", "10"))
MAX_IMAGE_SIZE_BYTES = MAX_IMAGE_SIZE_MB * 1024 * 1024
DATABASE_PATH = BASE_DIR / "assignmate.db"
UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def validate_openai_config():
    if not OPENAI_API_KEY:
        return "OPENAI_API_KEY is missing. Add it to the .env file or deployment secrets."
    if not OPENAI_MODEL:
        return "OPENAI_MODEL is missing. Set it to a supported model name."
    return None
