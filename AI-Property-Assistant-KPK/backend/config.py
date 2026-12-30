import os
from pathlib import Path
from dotenv import load_dotenv

# Disable Chroma telemetry for speed and offline stability
os.environ["ANONYMIZED_TELEMETRY"] = "False"

# Load environment variables from .env file if it exists
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Detect Vercel serverless environment
IS_VERCEL: bool = bool(os.getenv("VERCEL"))

POSTGRES_DB: str = os.getenv("POSTGRES_DB", "property_assistant")
POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "postgres")
POSTGRES_PORT: str = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")

DEFAULT_DB_URL = (
    "sqlite:////tmp/properties.db"
    if IS_VERCEL
    else f"postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)
DATABASE_URL: str = os.getenv("DATABASE_URL", DEFAULT_DB_URL)

# Gemini / Google LLM configuration
GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", os.getenv("GEMINI_API_KEY", ""))
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", GOOGLE_API_KEY)
GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# RAG / Knowledge Base & Chroma Configuration
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001")
DEFAULT_CHROMA_DIR = (
    "/tmp/vectorstore"
    if IS_VERCEL
    else str(PROJECT_ROOT / "data" / "vectorstore")
)
CHROMA_PERSIST_DIRECTORY: str = os.getenv(
    "CHROMA_PERSIST_DIRECTORY", DEFAULT_CHROMA_DIR
)
KNOWLEDGE_BASE_DIR: str = os.getenv(
    "KNOWLEDGE_BASE_DIR", str(PROJECT_ROOT / "documents" / "knowledge_base")
)

APP_ENV: str = os.getenv("APP_ENV", "development")

