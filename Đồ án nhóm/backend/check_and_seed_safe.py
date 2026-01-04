"""
Safe seed script - Checks database schema first, then inserts only existing columns
"""

import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.db import SessionLocal, engine
from sqlalchemy import text, inspect
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_table_columns(table_name):
    """Get list of columns in a table"""
    try:
        inspector = inspect(engine)
        columns = [col['name'] for col in inspector.get_columns(table_name)]
        return columns
    except Exception as e:
        logger.error(f"Error getting columns for {table_name}: {e}")
        return []

# Import data from seed script
from seed_shopping_support_data import SHOPPING_TIPS, KNOWLEDGE_ARTICLES

def safe_seed_tips(db):
    """Seed tips using only existing columns"""
    logger.info("Checking shopping_tips schema...")
    columns = get_table_columns('shopping_tips')
    logger.info(f"Available columns: {columns}")
    
    if not columns:
        logger.error("Table shopping_tips not found or no columns available")
        return 0
    
    added_count = 0
    for tip_data in SHOPPING_TIPS:
        # Check if exists
        check_query = text("SELECT COUNT(*) FROM shopping_tips WHERE title = :title")
        result = db.execute(check_query, {"title": tip_data["title"]})
        if result.scalar() > 0:
            logger.info(f"Tip already exists: {tip_data['title'][:50]}...")
            continue
        
        # Build INSERT query based on available columns
        available_cols = []
        values = {}
        
        if 'title' in columns:
            available_cols.append('title')
            values['title'] = tip_data["title"]
        
        # Try different possible column names for content
        content_col = None
        for col_name in ['content', 'text', 'description', 'body']:
            if col_name in columns:
                content_col = col_name
                break
        
        if content_col:
            available_cols.append(content_col)
            values[content_col] = tip_data["content"]
        else:
            logger.warning(f"No content column found. Available: {columns}")
            continue
        
        if 'category' in columns:
            available_cols.append('category')
            values['category'] = tip_data["category"]
        
        if 'icon' in columns:
            available_cols.append('icon')
            values['icon'] = tip_data.get("icon", "💡")
        
        if 'priority' in columns:
            available_cols.append('priority')
            values['priority'] = tip_data.get("priority", 5)
        
        if 'view_count' in columns:
            available_cols.append('view_count')
            values['view_count'] = 0
        
        if 'is_active' in columns:
            available_cols.append('is_active')
            values['is_active'] = 1
        
        if 'created_at' in columns:
            available_cols.append('created_at')
            values['created_at'] = 'GETDATE()'
        
        # Build and execute INSERT
        cols_str = ', '.join(available_cols)
        params_str = ', '.join([f":{col}" if col != 'created_at' else 'GETDATE()' for col in available_cols])
        
        insert_query = text(f"INSERT INTO shopping_tips ({cols_str}) VALUES ({params_str})")
        
        try:
            db.execute(insert_query, {k: v for k, v in values.items() if k != 'created_at'})
            added_count += 1
            logger.info(f"✓ Added tip: {tip_data['title'][:50]}...")
        except Exception as e:
            logger.error(f"Error adding tip '{tip_data['title'][:50]}...': {e}")
    
    db.commit()
    return added_count

def safe_seed_articles(db):
    """Seed articles using only existing columns"""
    logger.info("Checking knowledge_articles schema...")
    columns = get_table_columns('knowledge_articles')
    logger.info(f"Available columns: {columns}")
    
    if not columns:
        logger.error("Table knowledge_articles not found or no columns available")
        return 0
    
    added_count = 0
    for article_data in KNOWLEDGE_ARTICLES:
        # Check if exists
        check_query = text("SELECT COUNT(*) FROM knowledge_articles WHERE title = :title")
        result = db.execute(check_query, {"title": article_data["title"]})
        if result.scalar() > 0:
            logger.info(f"Article already exists: {article_data['title'][:50]}...")
            continue
        
        # Build INSERT query
        available_cols = []
        values = {}
        
        if 'title' in columns:
            available_cols.append('title')
            values['title'] = article_data["title"]
        
        if 'summary' in columns:
            available_cols.append('summary')
            values['summary'] = article_data.get("summary", "")
        
        # Try different possible column names for content
        content_col = None
        for col_name in ['content', 'text', 'body', 'description']:
            if col_name in columns:
                content_col = col_name
                break
        
        if content_col:
            available_cols.append(content_col)
            values[content_col] = article_data["content"]
        else:
            logger.warning(f"No content column found for article")
            continue
        
        if 'category' in columns:
            available_cols.append('category')
            values['category'] = article_data["category"]
        
        if 'article_type' in columns:
            available_cols.append('article_type')
            values['article_type'] = article_data.get("article_type", "guide")
        
        if 'image_url' in columns:
            available_cols.append('image_url')
            values['image_url'] = article_data.get("image_url")
        
        if 'author' in columns:
            available_cols.append('author')
            values['author'] = article_data.get("author")
        
        if 'tags' in columns:
            available_cols.append('tags')
            values['tags'] = article_data.get("tags")
        
        if 'icon' in columns:
            # Icon is required, use category-based icon
            icon_map = {
                'electronics': '📱',
                'fashion': '👗',
                'beauty': '✨',
                'home': '🏠',
                'guides': '📖'
            }
            available_cols.append('icon')
            values['icon'] = icon_map.get(article_data["category"], "📄")
        
        if 'view_count' in columns:
            available_cols.append('view_count')
            values['view_count'] = random.randint(50, 500)
        
        if 'like_count' in columns:
            available_cols.append('like_count')
            values['like_count'] = random.randint(10, 100)
        
        if 'is_featured' in columns:
            available_cols.append('is_featured')
            values['is_featured'] = 1 if article_data.get("is_featured", False) else 0
        
        if 'is_active' in columns:
            available_cols.append('is_active')
            values['is_active'] = 1
        
        if 'published_at' in columns:
            published_at = article_data.get("published_at", datetime.now())
            available_cols.append('published_at')
            values['published_at'] = published_at
        
        if 'created_at' in columns:
            available_cols.append('created_at')
            values['created_at'] = 'GETDATE()'
        
        # Build and execute INSERT
        cols_str = ', '.join(available_cols)
        params_dict = {k: v for k, v in values.items() if k not in ['created_at']}
        params_str = ', '.join([f":{col}" if col != 'created_at' else 'GETDATE()' for col in available_cols])
        
        insert_query = text(f"INSERT INTO knowledge_articles ({cols_str}) VALUES ({params_str})")
        
        try:
            db.execute(insert_query, params_dict)
            added_count += 1
            logger.info(f"✓ Added article: {article_data['title'][:50]}...")
        except Exception as e:
            logger.error(f"Error adding article '{article_data['title'][:50]}...': {e}")
            logger.exception("Full error:")
    
    db.commit()
    return added_count

def main():
    logger.info("=" * 70)
    logger.info("🌱 SAFE SEEDING - Schema-Aware")
    logger.info("=" * 70)
    
    db = SessionLocal()
    try:
        tips_count = safe_seed_tips(db)
        articles_count = safe_seed_articles(db)
        
        logger.info("=" * 70)
        logger.info(f"✓ Added {tips_count} tips and {articles_count} articles")
        logger.info("=" * 70)
        
    except Exception as e:
        logger.exception(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()

