import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"

class Settings(BaseSettings):
    BOT_TOKEN: str = "YOUR_TELEGRAM_BOT_TOKEN"
    GOOGLE_SHEET_NAME: str = "Velora Hotel Database"
    ADMIN_CHAT_ID: str = "YOUR_ADMIN_CHAT_ID_OR_TELEGRAM_USER_ID"
    BACKEND_URL: str = "http://localhost:8000"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    GEMINI_API_KEY: str = ""
    GROQ_API_KEY: str = ""
    
    ADMIN_USERNAME: str = "asrorsuperadmin"
    ADMIN_PASSWORD: str = "ilhomhamdamarguba"
    
    CARD_NUMBER: str = "9860 1701 0590 7738"
    CARD_OWNER: str = "Ahror Fayzullayev"
    
    # Path settings
    SHEETS_CREDS_PATH: str = str(BASE_DIR / "sheets_creds.json")
    CLIENT_SECRET_PATH: str = str(BASE_DIR / "client_secret.json")
    UPLOADS_DIR: Path = BASE_DIR / "uploads"

    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

# Ensure uploads directory exists
settings.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
