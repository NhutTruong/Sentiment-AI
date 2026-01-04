from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import event
from sqlalchemy.engine import Engine
import os
import logging
from pathlib import Path

# Import database configuration
try:
    from backend.config import DATABASE_URL
except ImportError:
    # Fallback if config not available
    DATABASE_URL = os.environ.get("DATABASE_URL")
    if not DATABASE_URL:
        sqlite_path = Path(__file__).resolve().parent / "dev.db"
        DATABASE_URL = f"sqlite:///{sqlite_path}"

logger = logging.getLogger(__name__)

# Connection args
connect_args = {}
engine_kwargs = {
    "pool_pre_ping": True,
    "echo": False  # Set to True for SQL debugging
}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
elif DATABASE_URL.startswith("mssql+pyodbc"):
    # Enable fast executemany for SQL Server pyodbc driver
    connect_args = {
        "fast_executemany": True,
        "timeout": 30
    }
    # Connection pool settings for SQL Server
    engine_kwargs.update({
        "pool_size": 10,
        "max_overflow": 20,
        "pool_recycle": 3600
    })
elif DATABASE_URL.startswith("postgresql"):
    # PostgreSQL connection pool settings
    engine_kwargs.update({
        "pool_size": 10,
        "max_overflow": 20
    })

try:
    engine = create_engine(DATABASE_URL, connect_args=connect_args, **engine_kwargs)
    logger.info(f"Database engine created: {DATABASE_URL.split('@')[-1] if '@' in DATABASE_URL else DATABASE_URL}")
except Exception as e:
    logger.error(f"Failed to create database engine: {e}")
    raise

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# SQL Server specific: Set ANSI_NULLS, QUOTED_IDENTIFIER, and UTF-8 encoding
@event.listens_for(engine, "connect")
def set_sqlserver_pragma(dbapi_conn, connection_record):
    if DATABASE_URL.startswith("mssql"):
        cursor = dbapi_conn.cursor()
        try:
            cursor.execute("SET ANSI_NULLS ON")
            cursor.execute("SET QUOTED_IDENTIFIER ON")
            # Ensure UTF-8 encoding for text data
            cursor.execute("SET TEXTSIZE 2147483647")  # Max text size
            # Set NLS_LANG equivalent for SQL Server (use Unicode)
            # SQL Server uses Unicode (NVARCHAR) for proper UTF-8 support
            cursor.execute("SET CONCAT_NULL_YIELDS_NULL ON")
            cursor.close()
        except Exception as e:
            logger.warning(f"Failed to set SQL Server session options: {e}")


def init_db():
    """Create all tables (for simple deployments). For production use Alembic migrations."""
    try:
        # Import all models to ensure they're registered with Base
        from backend.models import User, Complaint, AnalysisResult, ActivityLog, ShoppingArticle, SentimentHistory
        # Import other models that might exist
        try:
            from backend.product_tracking import ProductSnapshot
        except ImportError:
            pass
        try:
            from backend.models_gamification import UserPoints, Achievement, UserAchievement
        except ImportError:
            pass
        try:
            from backend.models import ShoppingTip, KnowledgeArticle
        except ImportError:
            pass
        
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        raise


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
