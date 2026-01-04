import os
from pathlib import Path

# Try to load .env file if python-dotenv is available
try:
    from dotenv import load_dotenv
    # Load .env file from backend directory
    env_path = Path(__file__).resolve().parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✓ Loaded environment variables from {env_path}")
except ImportError:
    # python-dotenv not installed, skip
    pass

# config.py — Quản lý cấu hình cho hệ thống Sentiview AI

# Get project root (Đồ án nhóm directory)
BASE_DIR = Path(__file__).resolve().parent.parent

# Preferred outputs directory: AI_models/outputs (if exists) or fallback to outputs/
AI_OUTPUTS = BASE_DIR / "AI_models" / "outputs"
DEFAULT_OUTPUTS = BASE_DIR.parent / "outputs"  # Fallback to root outputs/
OUTPUTS_DIR = AI_OUTPUTS if AI_OUTPUTS.exists() else DEFAULT_OUTPUTS

# === Checkpoint mô hình phân loại ===
PHOBERT_CKPT = str(OUTPUTS_DIR / "best_phobert.pt")
BILSTM_CKPT = str(OUTPUTS_DIR / "best_bilstm.pt")
SKLEARN_TFIDF = str(OUTPUTS_DIR / "tfidf_vectorizer.pkl")
SKLEARN_CLF = str(OUTPUTS_DIR / "logreg_model.pkl")

# === Mô hình AI nâng cao ===
SUMMARIZER_MODEL = "VietAI/vit5-base"
SENTIMENT_MODEL = "NlpHUST/bert-base-vietnamese-sentiment"
# REPLY_MODEL disabled - using rule-based fallback instead
# REPLY_MODEL = "VietAI/gpt2-vietnamese"

# === Email cấu hình ===
# Credentials should be provided via environment variables for security.
EMAIL_SENDER = os.environ.get("EMAIL_SENDER")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD")  # Prefer app password or secrets manager

# === Cấu hình giao diện ===
APP_TITLE = "Sentiview AI"
APP_TAGLINE = "Vietnamese Sentiment Analysis Platform"

# === Thiết lập kỹ thuật ===
MAX_TEXT_LENGTH = int(os.environ.get("MAX_TEXT_LENGTH", 256))
DEFAULT_LANGUAGE = os.environ.get("DEFAULT_LANGUAGE", "vi")
# DEVICE should be 'cpu' or 'cuda'; default to CPU for safer deployments
DEVICE = os.environ.get("DEVICE", "cpu").lower()

# Enable 8-bit model loading (requires bitsandbytes & CUDA). Default: disabled.
ENABLE_8BIT = str(os.environ.get("ENABLE_8BIT", "false")).lower() in ("1", "true", "yes")

# Optional Hugging Face cache directory
HF_HOME = os.environ.get("HF_HOME")
if HF_HOME:
    os.environ["HF_HOME"] = HF_HOME

# === API & Security ===
# If API_KEY is set, requests must include header 'x-api-key' with this value.
API_KEY = os.environ.get("API_KEY")

# === Shopee Configuration ===
# Note: Shopee crawler uses public API endpoints, no authentication needed

# Enable Playwright browser automation (recommended to bypass bot detection)
SHOPEE_USE_PLAYWRIGHT = os.environ.get("SHOPEE_USE_PLAYWRIGHT", "false").lower() in ("true", "1", "yes")
SHOPEE_PLAYWRIGHT_HEADLESS = os.environ.get("SHOPEE_PLAYWRIGHT_HEADLESS", "true").lower() in ("true", "1", "yes")
SHOPEE_PLAYWRIGHT_TIMEOUT = int(os.environ.get("SHOPEE_PLAYWRIGHT_TIMEOUT", "30000"))  # milliseconds

# Demo mode: Force use demo data (useful for demo/presentation)
SHOPEE_USE_DEMO_DATA = os.environ.get("SHOPEE_USE_DEMO_DATA", "false").lower() in ("true", "1", "yes")

# Rate limiting (simple in-memory default; for production use a shared store like Redis)
RATE_LIMIT_PER_MIN = int(os.environ.get("RATE_LIMIT_PER_MIN", 60))
RATE_LIMIT_BURST = int(os.environ.get("RATE_LIMIT_BURST", 120))

# Logging and monitoring
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
SENTRY_DSN = os.environ.get("SENTRY_DSN")

# === Redis Configuration ===
# Redis URL for caching and background jobs (RQ)
# Default: localhost:6379 (standard Redis installation)
REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

# === Database Configuration ===
# SQL Server configuration
SQL_SERVER_DRIVER = os.environ.get("SQL_SERVER_DRIVER", "ODBC Driver 18 for SQL Server")
SQL_SERVER_HOST = os.environ.get("SQL_SERVER_HOST", r"DESKTOP-9O80VBB\SQLEXPRESS")
SQL_SERVER_DB = os.environ.get("SQL_SERVER_DB", "Sentiview")
SQL_SERVER_USER = os.environ.get("SQL_SERVER_USER", "")  # Empty for Windows Authentication
SQL_SERVER_PASSWORD = os.environ.get("SQL_SERVER_PASSWORD", "")  # Empty for Windows Authentication

# Database URL - SQL Server or fallback to SQLite
USE_SQL_SERVER = os.environ.get("USE_SQL_SERVER", "true").lower() in ("true", "1", "yes")

if USE_SQL_SERVER:
    # Build SQL Server connection string
    if SQL_SERVER_USER and SQL_SERVER_PASSWORD:
        # SQL Authentication
        DATABASE_URL = (
            f"mssql+pyodbc://{SQL_SERVER_USER}:{SQL_SERVER_PASSWORD}@{SQL_SERVER_HOST}/{SQL_SERVER_DB}"
            f"?driver={SQL_SERVER_DRIVER.replace(' ', '+')}"
            f"&TrustServerCertificate=Yes&Encrypt=No&CharacterSet=UTF8"
        )
    else:
        # Windows Authentication (Trusted Connection)
        DATABASE_URL = (
            f"mssql+pyodbc://@{SQL_SERVER_HOST}/{SQL_SERVER_DB}"
            f"?driver={SQL_SERVER_DRIVER.replace(' ', '+')}"
            f"&Trusted_Connection=Yes&TrustServerCertificate=Yes&Encrypt=No&CharacterSet=UTF8"
        )
else:
    # Fallback to SQLite
    DATABASE_URL = os.environ.get("DATABASE_URL")
    if not DATABASE_URL:
        sqlite_path = BASE_DIR / "backend" / "dev.db"
        DATABASE_URL = f"sqlite:///{sqlite_path}"

