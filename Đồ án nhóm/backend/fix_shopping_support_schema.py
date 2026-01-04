"""
Script to add missing columns to shopping_tips and knowledge_articles tables
Run this script to update the database schema for SQL Server
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.db import engine, SessionLocal
from sqlalchemy import text, inspect
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_table_exists(table_name):
    """Check if a table exists"""
    try:
        inspector = inspect(engine)
        return table_name in inspector.get_table_names()
    except Exception as e:
        logger.error(f"Error checking table {table_name}: {e}")
        return False

def check_column_exists(table_name, column_name):
    """Check if a column exists in a table"""
    try:
        inspector = inspect(engine)
        columns = [col['name'] for col in inspector.get_columns(table_name)]
        return column_name in columns
    except Exception as e:
        logger.warning(f"Error checking column {column_name} in {table_name}: {e}")
        return False

def fix_shopping_tips_schema():
    """Add missing columns to shopping_tips table"""
    logger.info("Checking shopping_tips table schema...")
    
    if not check_table_exists('shopping_tips'):
        logger.info("Table shopping_tips does not exist. It will be created by SQLAlchemy.")
        return
    
    columns_to_add = {
        'icon': ('NVARCHAR(100) NULL', 'NVARCHAR(100)'),
        'priority': ('INT DEFAULT 0', 'INT'),
        'view_count': ('INT DEFAULT 0', 'INT'),
        'created_by': ('INT NULL', 'INT'),
    }
    
    for column_name, (full_def, type_only) in columns_to_add.items():
        if not check_column_exists('shopping_tips', column_name):
            try:
                logger.info(f"Adding column {column_name} to shopping_tips...")
                with engine.begin() as conn:
                    conn.execute(text(f"ALTER TABLE shopping_tips ADD {column_name} {full_def}"))
                logger.info(f"✓ Added column {column_name} to shopping_tips")
            except Exception as e:
                logger.error(f"Error adding column {column_name}: {e}")
        else:
            logger.info(f"Column {column_name} already exists in shopping_tips")
    
    logger.info("✓ shopping_tips schema check completed")

def fix_knowledge_articles_schema():
    """Add missing columns to knowledge_articles table"""
    logger.info("Checking knowledge_articles table schema...")
    
    if not check_table_exists('knowledge_articles'):
        logger.info("Table knowledge_articles does not exist. It will be created by SQLAlchemy.")
        return
    
    # SQL Server specific column definitions
    columns_to_add = [
        ('article_type', 'NVARCHAR(50)', "NOT NULL DEFAULT 'guide'"),
        ('image_url', 'NVARCHAR(500)', 'NULL'),
        ('author', 'NVARCHAR(255)', 'NULL'),
        ('tags', 'NTEXT', 'NULL'),
        ('view_count', 'INT', 'DEFAULT 0'),
        ('like_count', 'INT', 'DEFAULT 0'),
        ('is_featured', 'BIT', 'DEFAULT 0'),
        ('published_at', 'DATETIME2', 'NULL'),
        ('created_by', 'INT', 'NULL'),
    ]
    
    for column_name, column_type, column_constraint in columns_to_add:
        if not check_column_exists('knowledge_articles', column_name):
            try:
                logger.info(f"Adding column {column_name} to knowledge_articles...")
                with engine.begin() as conn:
                    # For NOT NULL columns with default, add as nullable first
                    if 'NOT NULL' in column_constraint:
                        # Add as nullable first
                        nullable_def = f"{column_name} {column_type} NULL"
                        conn.execute(text(f"ALTER TABLE knowledge_articles ADD {nullable_def}"))
                        
                        # Update existing rows with default value
                        default_value = "guide" if column_name == "article_type" else None
                        if default_value:
                            conn.execute(text(f"UPDATE knowledge_articles SET {column_name} = '{default_value}' WHERE {column_name} IS NULL"))
                        
                        # Now make it NOT NULL
                        conn.execute(text(f"ALTER TABLE knowledge_articles ALTER COLUMN {column_name} {column_type} NOT NULL"))
                    else:
                        # For nullable columns
                        full_def = f"{column_name} {column_type} {column_constraint}"
                        conn.execute(text(f"ALTER TABLE knowledge_articles ADD {full_def}"))
                        
                logger.info(f"✓ Added column {column_name} to knowledge_articles")
            except Exception as e:
                logger.error(f"Error adding column {column_name}: {e}")
                logger.exception("Full error details:")
        else:
            logger.info(f"Column {column_name} already exists in knowledge_articles")
    
    logger.info("✓ knowledge_articles schema check completed")

def main():
    """Main function"""
    logger.info("=" * 60)
    logger.info("Starting database schema fix for Shopping Support...")
    logger.info("=" * 60)
    
    try:
        # Fix shopping_tips table
        fix_shopping_tips_schema()
        
        # Fix knowledge_articles table
        fix_knowledge_articles_schema()
        
        logger.info("=" * 60)
        logger.info("✓ Database schema fix completed successfully!")
        logger.info("=" * 60)
        logger.info("\nNext steps:")
        logger.info("1. Restart your backend server")
        logger.info("2. The tables will be created automatically if they don't exist")
        logger.info("3. If tables already exist, missing columns have been added")
        
    except Exception as e:
        logger.exception(f"Error fixing schema: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
