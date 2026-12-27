"""Central configuration for GovDoc AI."""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Application settings loaded from environment variables."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-govdoc-ai-secret-change-in-production")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")

    # Upload limits & allowed formats
    MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
    MAX_CONTENT_LENGTH = MAX_UPLOAD_SIZE_MB * 1024 * 1024
    ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}

    # Database & Storage Backend
    DB_MODE = os.getenv("DB_MODE", "auto").lower()
    SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
    SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()
    SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    SUPABASE_BUCKET = os.getenv("SUPABASE_BUCKET", "government-documents")

    LOCAL_DB_PATH = str(BASE_DIR / os.getenv("LOCAL_DB_PATH", "storage/govdoc_ai.db"))
    LOCAL_UPLOAD_DIR = str(BASE_DIR / os.getenv("LOCAL_UPLOAD_DIR", "storage/uploads"))

    # AI / OCR / Verification thresholds
    OCR_ENGINE = os.getenv("OCR_ENGINE", "auto").lower()
    OCR_CONFIDENCE_THRESHOLD = float(os.getenv("OCR_CONFIDENCE_THRESHOLD", "80.0"))
    NAME_MATCH_THRESHOLD = float(os.getenv("NAME_MATCH_THRESHOLD", "95.0"))
    NAME_REVIEW_THRESHOLD = float(os.getenv("NAME_REVIEW_THRESHOLD", "80.0"))
    INCOME_CERT_VALIDITY_DAYS = int(os.getenv("INCOME_CERT_VALIDITY_DAYS", "365"))

    # Local LLM (Ollama)
    OLLAMA_ENABLED = os.getenv("OLLAMA_ENABLED", "false").lower() == "true"
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

    @classmethod
    def use_supabase(cls) -> bool:
        if cls.DB_MODE == "supabase":
            return bool(cls.SUPABASE_URL and cls.SUPABASE_KEY)
        if cls.DB_MODE == "local":
            return False
        # auto mode
        return bool(cls.SUPABASE_URL and cls.SUPABASE_KEY)

    @classmethod
    def ensure_dirs(cls) -> None:
        Path(cls.LOCAL_DB_PATH).parent.mkdir(parents=True, exist_ok=True)
        Path(cls.LOCAL_UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
