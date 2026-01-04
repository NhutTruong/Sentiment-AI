"""
Script to fix UTF-8 encoding issues in SQL Server database
Run this script to update existing columns to use Unicode (NVARCHAR) types
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.db import engine, get_db
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fix_sentiment_history_encoding():
    """Fix encoding for sentiment_history table"""
    try:
        with engine.connect() as conn:
            # Check if using SQL Server
            if not engine.url.drivername.startswith('mssql'):
                logger.info("Not using SQL Server, skipping encoding fix")
                return
            
            logger.info("Fixing UTF-8 encoding for sentiment_history table...")
            
            # Check current column types
            check_sql = """
            SELECT COLUMN_NAME, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_NAME = 'sentiment_history'
            AND COLUMN_NAME IN ('text', 'text_preview', 'verdict', 'sentiment_category', 'confidence_level', 'label')
            """
            
            result = conn.execute(text(check_sql))
            columns = result.fetchall()
            
            logger.info(f"Current column types: {columns}")
            
            # Update columns to NVARCHAR/NTEXT for Unicode support
            alter_queries = [
                "ALTER TABLE sentiment_history ALTER COLUMN text_preview NVARCHAR(200)",
                "ALTER TABLE sentiment_history ALTER COLUMN label NVARCHAR(50)",
                "ALTER TABLE sentiment_history ALTER COLUMN verdict NVARCHAR(100)",
                "ALTER TABLE sentiment_history ALTER COLUMN sentiment_category NVARCHAR(50)",
                "ALTER TABLE sentiment_history ALTER COLUMN confidence_level NVARCHAR(50)",
                "ALTER TABLE sentiment_history ALTER COLUMN text NTEXT",
                "ALTER TABLE sentiment_history ALTER COLUMN result_data NTEXT",
            ]
            
            for query in alter_queries:
                try:
                    conn.execute(text(query))
                    conn.commit()
                    logger.info(f"✓ Executed: {query}")
                except Exception as e:
                    logger.warning(f"⚠ Could not execute {query}: {e}")
                    # Column might already be correct type
                    conn.rollback()
            
            logger.info("✅ UTF-8 encoding fix completed!")
            
    except Exception as e:
        logger.error(f"❌ Error fixing encoding: {e}", exc_info=True)

if __name__ == "__main__":
    print("=" * 60)
    print("🔧 Fixing UTF-8 Encoding in SQL Server Database")
    print("=" * 60)
    print()
    print("⚠️  WARNING: This will alter table columns.")
    print("Make sure you have a backup before proceeding!")
    print()
    response = input("Continue? (yes/no): ")
    if response.lower() in ('yes', 'y'):
        fix_sentiment_history_encoding()
    else:
        print("Cancelled.")

