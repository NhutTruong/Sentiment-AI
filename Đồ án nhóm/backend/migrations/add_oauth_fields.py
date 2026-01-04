"""
Migration: Add OAuth2 fields to User model
Run this migration to add oauth_provider and oauth_id columns
Supports both SQL Server and PostgreSQL
"""
from sqlalchemy import text, inspect
from backend.db import engine
import logging
import os

logger = logging.getLogger(__name__)

def is_sql_server():
    """Check if using SQL Server"""
    return os.environ.get("USE_SQL_SERVER", "true").lower() in ("true", "1", "yes")

def upgrade():
    """Add OAuth2 columns to users table"""
    with engine.connect() as conn:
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
                logger.info("OAuth2 columns already exist, skipping migration")
                return
            
            # Add oauth_provider column
            if is_sql_server():
                # SQL Server syntax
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
            
            conn.commit()
            logger.info("✓ OAuth2 columns added successfully")
            
        except Exception as e:
            logger.error(f"Migration failed: {e}")
            conn.rollback()
            raise

def downgrade():
    """Remove OAuth2 columns"""
    with engine.connect() as conn:
        try:
            if is_sql_server():
                # SQL Server syntax
                try:
                    conn.execute(text("DROP INDEX idx_users_oauth_provider ON users"))
                except:
                    pass
                conn.execute(text("ALTER TABLE users DROP COLUMN oauth_provider"))
                conn.execute(text("ALTER TABLE users DROP COLUMN oauth_id"))
            else:
                # PostgreSQL syntax
                conn.execute(text("DROP INDEX IF EXISTS idx_users_oauth_provider"))
                conn.execute(text("ALTER TABLE users DROP COLUMN IF EXISTS oauth_provider"))
                conn.execute(text("ALTER TABLE users DROP COLUMN IF EXISTS oauth_id"))
            conn.commit()
            logger.info("✓ OAuth2 columns removed")
        except Exception as e:
            logger.error(f"Rollback failed: {e}")
            conn.rollback()
            raise

if __name__ == "__main__":
    upgrade()

