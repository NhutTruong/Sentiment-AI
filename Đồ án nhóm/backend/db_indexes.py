"""
Database Indexes Creation Script
Creates performance indexes for optimized queries
Run: python -m backend.db_indexes
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import text, Index
from backend.db import engine, Base
from backend.models import SentimentHistory, User
import logging
import os

logger = logging.getLogger(__name__)

def is_sql_server():
    """Check if using SQL Server"""
    return os.environ.get("USE_SQL_SERVER", "true").lower() in ("true", "1", "yes")

def create_indexes():
    """Create performance indexes"""
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            logger.info("Creating database indexes...")
            
            if is_sql_server():
                # SQL Server syntax
                indexes = [
                    # SentimentHistory indexes
                    ("idx_sentiment_user_created", """
                        CREATE NONCLUSTERED INDEX idx_sentiment_user_created 
                        ON sentiment_history(user_id, created_at DESC)
                    """),
                    ("idx_sentiment_score", """
                        CREATE NONCLUSTERED INDEX idx_sentiment_score 
                        ON sentiment_history(score)
                    """),
                    ("idx_sentiment_positive", """
                        CREATE NONCLUSTERED INDEX idx_sentiment_positive 
                        ON sentiment_history(is_positive)
                    """),
                    ("idx_sentiment_engine", """
                        CREATE NONCLUSTERED INDEX idx_sentiment_engine 
                        ON sentiment_history(engine)
                    """),
                    # User indexes
                    ("idx_user_email", """
                        CREATE UNIQUE NONCLUSTERED INDEX idx_user_email 
                        ON users(email)
                        WHERE email IS NOT NULL
                    """),
                    ("idx_user_oauth", """
                        CREATE NONCLUSTERED INDEX idx_user_oauth 
                        ON users(oauth_provider, oauth_id)
                        WHERE oauth_provider IS NOT NULL
                    """),
                ]
            else:
                # PostgreSQL syntax
                indexes = [
                    # SentimentHistory indexes
                    ("idx_sentiment_user_created", """
                        CREATE INDEX IF NOT EXISTS idx_sentiment_user_created 
                        ON sentiment_history(user_id, created_at DESC)
                    """),
                    ("idx_sentiment_score", """
                        CREATE INDEX IF NOT EXISTS idx_sentiment_score 
                        ON sentiment_history(score)
                    """),
                    ("idx_sentiment_positive", """
                        CREATE INDEX IF NOT EXISTS idx_sentiment_positive 
                        ON sentiment_history(is_positive)
                    """),
                    ("idx_sentiment_engine", """
                        CREATE INDEX IF NOT EXISTS idx_sentiment_engine 
                        ON sentiment_history(engine)
                    """),
                    # User indexes
                    ("idx_user_email", """
                        CREATE UNIQUE INDEX IF NOT EXISTS idx_user_email 
                        ON users(email)
                    """),
                    ("idx_user_oauth", """
                        CREATE INDEX IF NOT EXISTS idx_user_oauth 
                        ON users(oauth_provider, oauth_id)
                    """),
                ]
            
            created = 0
            skipped = 0
            
            for index_name, index_sql in indexes:
                try:
                    conn.execute(text(index_sql))
                    logger.info(f"✓ Created index: {index_name}")
                    created += 1
                except Exception as e:
                    error_msg = str(e).lower()
                    if "already exists" in error_msg or "duplicate" in error_msg:
                        logger.info(f"⊘ Index already exists: {index_name}")
                        skipped += 1
                    else:
                        logger.warning(f"⚠ Failed to create index {index_name}: {e}")
            
            trans.commit()
            logger.info(f"✓ Index creation complete: {created} created, {skipped} skipped")
            
        except Exception as e:
            logger.error(f"✗ Index creation failed: {e}")
            trans.rollback()
            raise

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    create_indexes()
