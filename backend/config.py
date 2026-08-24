import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./meetings.db")
    WHISPER_MODEL: str = os.getenv("WHISPER_MODEL", "whisper-1")
    SUMMARY_MODEL: str = os.getenv("SUMMARY_MODEL", "gpt-4o-mini")
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    MAX_CHUNK_CHARS: int = int(os.getenv("MAX_CHUNK_CHARS", "12000"))  # ~ token-safe chunk size


settings = Settings()

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
