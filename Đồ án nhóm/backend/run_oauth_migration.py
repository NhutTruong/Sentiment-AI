"""
Quick migration script to add OAuth2 fields
Run this from the project root: python backend/run_oauth_migration.py
"""
import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import text
from backend.db import engine
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def is_sql_server():
    """Check if using SQL Server"""
    return os.environ.get("USE_SQL_SERVER", "true").lower() in ("true", "1", "yes")

def upgrade():
    """Add OAuth2 columns to users table"""
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            # Check if columns already exist
            if is_sql_server():
                # SQL Server syntax
                check_query = text("""
                    SELECT column_name 
                    FROM INFORMATION_SCHEMA.COLUMNS 
                    WHERE TABLE_NAME = 'users' AND COLUMN_NAME = 'oauth_provider'
                """)
            else:
                # PostgreSQL syntax
                check_query = text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='users' AND column_name='oauth_provider'
                """)
            
            result = conn.execute(check_query)
            if result.fetchone():
                logger.info("✓ OAuth2 columns already exist, skipping migration")
                trans.commit()
                return
            
            logger.info("Adding OAuth2 columns to users table...")
            
            # Add oauth_provider column
            if is_sql_server():
                # SQL Server syntax - use NVARCHAR for Unicode support
                conn.execute(text("""
                    ALTER TABLE users 
                    ADD oauth_provider NVARCHAR(50) NULL
                """))
                
                conn.execute(text("""
                    ALTER TABLE users 
                    ADD oauth_id NVARCHAR(255) NULL
                """))
                
                # Create index on oauth_provider (SQL Server)
                try:
                    conn.execute(text("""
                        CREATE INDEX idx_users_oauth_provider ON users(oauth_provider)
                    """))
                except Exception as e:
                    logger.warning(f"Index creation failed (may already exist): {e}")
            else:
                # PostgreSQL syntax
                conn.execute(text("""
                    ALTER TABLE users 
                    ADD COLUMN oauth_provider VARCHAR(50) NULL
                """))
                
                conn.execute(text("""
                    ALTER TABLE users 
                    ADD COLUMN oauth_id VARCHAR(255) NULL
                """))
                
                # Create index on oauth_provider (PostgreSQL)
                try:
                    conn.execute(text("""
                        CREATE INDEX idx_users_oauth_provider ON users(oauth_provider)
                    """))
                except Exception as e:
                    logger.warning(f"Index creation failed (may already exist): {e}")
            
            trans.commit()
            logger.info("✓ OAuth2 columns added successfully!")
            
        except Exception as e:
            logger.error(f"✗ Migration failed: {e}")
            trans.rollback()
            raise

if __name__ == "__main__":
    try:
        upgrade()
    except Exception as e:
        logger.error(f"Migration error: {e}")
        sys.exit(1)

