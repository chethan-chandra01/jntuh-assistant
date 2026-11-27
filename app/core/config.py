"""Central configuration. All secrets/settings come from environment variables (.env)."""
import os
from pathlib import Path

from dotenv import load_dotenv

# backend/  (this file is backend/app/core/config.py)
BASE_DIR = Path(__file__).resolve().parents[2]

# Load backend/.env regardless of the directory uvicorn is started from
load_dotenv(BASE_DIR / ".env")


class Settings:
    APP_NAME: str = "JNTUH Assistance Platform"
    APP_TAGLINE: str = "Your AI Academic Assistant"
    VERSION: str = "0.1.0"

    # Gemini key is read ONLY on the backend - it is never sent to the frontend
    GEMINI_API_KEY: str | None = os.getenv("GEMINI_API_KEY")

    # Same folder ingest.py writes to (backend/data/vector_store), made absolute so it
    # works no matter which directory the server is started from
    VECTOR_STORE_DIR: Path = Path(os.getenv("VECTOR_STORE_DIR", BASE_DIR / "data" / "vector_store"))

    # Comma-separated list of frontend origins allowed to call the API
    CORS_ORIGINS: list[str] = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if o.strip()
    ]


settings = Settings()
