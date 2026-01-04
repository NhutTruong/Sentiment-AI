"""
Shopping Support Tips and Knowledge Articles API Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

from backend.db import get_db
from backend.auth import get_current_user_optional, get_current_admin
from backend.models import User
import logging

logger = logging.getLogger(__name__)

# Import models with error handling
try:
    from backend.models import ShoppingTip, KnowledgeArticle
    HAS_SHOPPING_MODELS = True
except ImportError as e:
    HAS_SHOPPING_MODELS = False
    ShoppingTip = None
    KnowledgeArticle = None
    logger.warning(f"ShoppingTip/KnowledgeArticle models not available: {e}")

router = APIRouter(prefix="/shopping-support", tags=["Shopping Support"])

# Request/Response Models
class ShoppingTipCreate(BaseModel):
    title: str
    content: str
    category: str
    icon: Optional[str] = None
    priority: Optional[int] = 0

class ShoppingTipUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    icon: Optional[str] = None
    priority: Optional[int] = None
    is_active: Optional[bool] = None

class KnowledgeArticleCreate(BaseModel):
    title: str
    summary: Optional[str] = None
    content: str
    category: str
    article_type: Optional[str] = "guide"
    image_url: Optional[str] = None
    author: Optional[str] = None
    tags: Optional[str] = None
    is_featured: Optional[bool] = False

class KnowledgeArticleUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    article_type: Optional[str] = None
    image_url: Optional[str] = None
    author: Optional[str] = None
    tags: Optional[str] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None

# Shopping Tips Endpoints
@router.get("/tips")
async def get_shopping_tips(
    category: Optional[str] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search in title and content"),
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query(None, description="Sort by: priority, created_at, view_count"),
    order: Optional[str] = Query("desc", description="Order: asc or desc"),
    db: Session = Depends(get_db)
):
    """Get shopping tips - Professional, customer-attracting content"""
    try:
        if not HAS_SHOPPING_MODELS:
            return {"total": 0, "tips": []}
        
        # Use raw SQL only - no ORM queries
        from sqlalchemy import text
        
        # Build WHERE clause
        where_conditions = ["is_active = 1"]
        params = {}
        
        if category:
            where_conditions.append("category = :category")
            params["category"] = category
        
        if search:
            where_conditions.append("(title LIKE :search OR description LIKE :search)")
            params["search"] = f"%{search}%"
        
        where_clause = " AND ".join(where_conditions)
        
        # Build ORDER BY
        order_clause = "created_at DESC"
        if sort_by == "priority":
            order_clause = f"COALESCE(priority, 0) {'DESC' if order == 'desc' else 'ASC'}"
        elif sort_by == "view_count":
            order_clause = f"COALESCE(view_count, 0) {'DESC' if order == 'desc' else 'ASC'}"
        else:
            order_clause = f"created_at {'DESC' if order == 'desc' else 'ASC'}"
        
        # Count total
        count_query = text(f"SELECT COUNT(*) FROM shopping_tips WHERE {where_clause}")
        result = db.execute(count_query, params)
        total = result.scalar() or 0
        
        # Get tips - use description column instead of content
        select_query = text(f"""
            SELECT id, title, description, category, icon, 
                   COALESCE(priority, 0) as priority,
                   COALESCE(view_count, 0) as view_count,
                   created_at
            FROM shopping_tips
            WHERE {where_clause}
            ORDER BY {order_clause}
            OFFSET :offset ROWS
            FETCH NEXT :limit ROWS ONLY
        """)
        params["offset"] = offset
        params["limit"] = limit
        
        result = db.execute(select_query, params)
        rows = result.fetchall()
        
        tips = []
        for row in rows:
            # Handle both description and content column names
            content_value = getattr(row, 'description', None) or getattr(row, 'content', None) or ""
            tips.append({
                "id": row.id,
                "title": row.title or "",
                "content": content_value,
                "category": row.category or "",
                "icon": row.icon,
                "priority": row.priority or 0,
                "view_count": row.view_count or 0,
                "created_at": row.created_at.isoformat() if row.created_at else None
            })
        
        return {
            "total": total,
            "tips": tips
        }
    except Exception as e:
        logger.error(f"Error getting shopping tips: {e}", exc_info=True)
        return {"total": 0, "tips": []}

@router.get("/tips/categories")
async def get_tip_categories(db: Session = Depends(get_db)):
    """Get all tip categories"""
    try:
        if not HAS_SHOPPING_MODELS:
            return {"categories": []}
        
        # Use raw SQL to avoid ORM column mapping issues
        from sqlalchemy import text
        
        query = text("""
            SELECT DISTINCT category 
            FROM shopping_tips 
            WHERE is_active = 1 
            ORDER BY category
        """)
        
        result = db.execute(query)
        categories = [row[0] for row in result.fetchall()]
        
        return {
            "categories": categories
        }
    except Exception as e:
        logger.error(f"Error getting tip categories: {e}", exc_info=True)
        return {"categories": []}

@router.get("/tips/{tip_id}")
async def get_shopping_tip(
    tip_id: int,
    db: Session = Depends(get_db)
):
    """Get a single shopping tip by ID"""
    if not HAS_SHOPPING_MODELS:
        raise HTTPException(status_code=503, detail="ShoppingTip model not available")
    
    # Use raw SQL to handle description column
    from sqlalchemy import text
    
    query = text("""
        SELECT id, title, description, category, icon, priority, 
               view_count, is_active, created_at
        FROM shopping_tips
        WHERE id = :tip_id AND is_active = 1
    """)
    
    result = db.execute(query, {"tip_id": tip_id})
    row = result.fetchone()
    
    if not row:
        raise HTTPException(status_code=404, detail="Tip not found")
    
    # Increment view count
    update_query = text("UPDATE shopping_tips SET view_count = COALESCE(view_count, 0) + 1 WHERE id = :tip_id")
    db.execute(update_query, {"tip_id": tip_id})
    db.commit()
    
    content_value = getattr(row, 'description', None) or getattr(row, 'content', None) or ""
    
    return {
        "id": row.id,
        "title": row.title or "",
        "content": content_value,
        "category": row.category or "",
        "icon": row.icon,
        "priority": row.priority or 0,
        "view_count": (row.view_count or 0) + 1,
        "created_at": row.created_at.isoformat() if row.created_at else None
    }

@router.post("/tips")
async def create_shopping_tip(
    tip_data: ShoppingTipCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create a new shopping tip (admin only)"""
    if not HAS_SHOPPING_MODELS:
        raise HTTPException(status_code=503, detail="ShoppingTip model not available")
    
    # Use raw SQL to insert into description column
    from sqlalchemy import text
    
    insert_query = text("""
        INSERT INTO shopping_tips (title, description, category, icon, priority, is_active, created_by, created_at, updated_at)
        OUTPUT INSERTED.id, INSERTED.title, INSERTED.description, INSERTED.category, INSERTED.icon, INSERTED.priority
        VALUES (:title, :description, :category, :icon, :priority, 1, :created_by, GETDATE(), GETDATE())
    """)
    
    result = db.execute(insert_query, {
        "title": tip_data.title,
        "description": tip_data.content,  # Map content to description
        "category": tip_data.category,
        "icon": tip_data.icon,
        "priority": tip_data.priority or 0,
        "created_by": current_admin.id
    })
    
    row = result.fetchone()
    db.commit()
    
    return {
        "id": row.id,
        "title": row.title,
        "content": row.description or "",  # Return as content for API consistency
        "category": row.category,
        "icon": row.icon,
        "priority": row.priority
    }

@router.put("/tips/{tip_id}")
async def update_shopping_tip(
    tip_id: int,
    tip_data: ShoppingTipUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update a shopping tip (admin only)"""
    if not HAS_SHOPPING_MODELS:
        raise HTTPException(status_code=503, detail="ShoppingTip model not available")
    
    # Use raw SQL to update description column
    from sqlalchemy import text
    
    # Check if tip exists
    check_query = text("SELECT COUNT(*) FROM shopping_tips WHERE id = :tip_id")
    result = db.execute(check_query, {"tip_id": tip_id})
    if result.scalar() == 0:
        raise HTTPException(status_code=404, detail="Tip not found")
    
    # Build update query dynamically
    updates = []
    params = {"tip_id": tip_id}
    
    if tip_data.title is not None:
        updates.append("title = :title")
        params["title"] = tip_data.title
    if tip_data.content is not None:
        updates.append("description = :description")
        params["description"] = tip_data.content  # Map content to description
    if tip_data.category is not None:
        updates.append("category = :category")
        params["category"] = tip_data.category
    if tip_data.icon is not None:
        updates.append("icon = :icon")
        params["icon"] = tip_data.icon
    if tip_data.priority is not None:
        updates.append("priority = :priority")
        params["priority"] = tip_data.priority
    if tip_data.is_active is not None:
        updates.append("is_active = :is_active")
        params["is_active"] = 1 if tip_data.is_active else 0
    
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    updates.append("updated_at = GETDATE()")
    
    update_query = text(f"""
        UPDATE shopping_tips 
        SET {', '.join(updates)}
        WHERE id = :tip_id
    """)
    
    db.execute(update_query, params)
    db.commit()
    
    # Get updated tip
    select_query = text("SELECT id, title, description, category FROM shopping_tips WHERE id = :tip_id")
    result = db.execute(select_query, {"tip_id": tip_id})
    row = result.fetchone()
    
    return {
        "id": row.id,
        "title": row.title,
        "content": row.description or "",  # Return as content
        "category": row.category
    }

@router.delete("/tips/{tip_id}")
async def delete_shopping_tip(
    tip_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete a shopping tip (admin only)"""
    if not HAS_SHOPPING_MODELS:
        raise HTTPException(status_code=503, detail="ShoppingTip model not available")
    
    # Use raw SQL to avoid ORM issues
    from sqlalchemy import text
    
    # Check if tip exists
    check_query = text("SELECT COUNT(*) FROM shopping_tips WHERE id = :tip_id")
    result = db.execute(check_query, {"tip_id": tip_id})
    if result.scalar() == 0:
        raise HTTPException(status_code=404, detail="Tip not found")
    
    # Delete tip
    delete_query = text("DELETE FROM shopping_tips WHERE id = :tip_id")
    db.execute(delete_query, {"tip_id": tip_id})
    db.commit()
    
    return {"message": "Tip deleted successfully"}

# Knowledge Articles Endpoints
@router.get("/knowledge")
async def get_knowledge_articles(
    category: Optional[str] = Query(None, description="Filter by category"),
    article_type: Optional[str] = Query(None, description="Filter by type: review, case-study, guide"),
    search: Optional[str] = Query(None, description="Search in title, summary, and content"),
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query(None, description="Sort by: created_at, view_count, like_count"),
    order: Optional[str] = Query("desc", description="Order: asc or desc"),
    featured_only: Optional[bool] = Query(False, description="Get only featured articles"),
    db: Session = Depends(get_db)
):
    """Get knowledge articles"""
    try:
        if not HAS_SHOPPING_MODELS:
            return {"total": 0, "articles": []}
        
        # Use raw SQL query to avoid SQLAlchemy column issues
        from sqlalchemy import text
        
        # Build WHERE clause
        where_conditions = ["is_active = 1"]
        params = {}
        
        if category:
            where_conditions.append("category = :category")
            params["category"] = category
        
        if article_type:
            where_conditions.append("article_type = :article_type")
            params["article_type"] = article_type
        
        if featured_only:
            where_conditions.append("is_featured = 1")
        
        if search:
            where_conditions.append("(title LIKE :search OR summary LIKE :search OR content LIKE :search)")
            params["search"] = f"%{search}%"
        
        where_clause = " AND ".join(where_conditions)
        
        # Build ORDER BY
        order_clause = "created_at DESC"
        if sort_by == "view_count":
            order_clause = f"view_count {'DESC' if order == 'desc' else 'ASC'}"
        elif sort_by == "like_count":
            order_clause = f"like_count {'DESC' if order == 'desc' else 'ASC'}"
        else:
            order_clause = f"created_at {'DESC' if order == 'desc' else 'ASC'}"
        
        # Count total
        count_query = text(f"SELECT COUNT(*) FROM knowledge_articles WHERE {where_clause}")
        result = db.execute(count_query, params)
        total = result.scalar() or 0
        
        # Get articles - only select columns that are safe
        select_query = text(f"""
            SELECT id, title, summary, content, category, 
                   COALESCE(article_type, 'guide') as article_type,
                   image_url, author, tags,
                   COALESCE(view_count, 0) as view_count,
                   COALESCE(like_count, 0) as like_count,
                   COALESCE(is_featured, 0) as is_featured,
                   published_at, created_at
            FROM knowledge_articles
            WHERE {where_clause}
            ORDER BY {order_clause}
            OFFSET :offset ROWS
            FETCH NEXT :limit ROWS ONLY
        """)
        params["offset"] = offset
        params["limit"] = limit
        
        result = db.execute(select_query, params)
        rows = result.fetchall()
        
        articles = []
        for row in rows:
            articles.append({
                "id": row.id,
                "title": row.title or "",
                "summary": row.summary or "",
                "content": (row.content or "")[:500] if row.content and len(row.content) > 500 else (row.content or ""),
                "category": row.category or "",
                "article_type": row.article_type or "guide",
                "image_url": row.image_url,
                "author": row.author,
                "tags": row.tags,
                "view_count": row.view_count or 0,
                "like_count": row.like_count or 0,
                "is_featured": bool(row.is_featured),
                "published_at": row.published_at.isoformat() if row.published_at else None,
                "created_at": row.created_at.isoformat() if row.created_at else None
            })
        
        return {
            "total": total,
            "articles": articles
        }
    except Exception as e:
        logger.error(f"Error getting knowledge articles: {e}", exc_info=True)
        # Fallback to empty result
        return {"total": 0, "articles": []}

@router.get("/knowledge/categories")
async def get_knowledge_categories(db: Session = Depends(get_db)):
    """Get all knowledge article categories"""
    try:
        if not HAS_SHOPPING_MODELS:
            return {"categories": []}
        
        # Use raw SQL to avoid ORM column mapping issues
        from sqlalchemy import text
        
        query = text("""
            SELECT DISTINCT category 
            FROM knowledge_articles 
            WHERE is_active = 1 
            ORDER BY category
        """)
        
        result = db.execute(query)
        categories = [row[0] for row in result.fetchall()]
        
        return {
            "categories": categories
        }
    except Exception as e:
        logger.error(f"Error getting knowledge categories: {e}", exc_info=True)
        return {"categories": []}

@router.get("/knowledge/{article_id}")
async def get_knowledge_article(
    article_id: int,
    db: Session = Depends(get_db)
):
    """Get a single knowledge article by ID"""
    if not HAS_SHOPPING_MODELS:
        raise HTTPException(status_code=503, detail="KnowledgeArticle model not available")
    
    # Use raw SQL to avoid ORM column mapping issues
    from sqlalchemy import text
    
    query = text("""
        SELECT id, title, summary, content, category, article_type, 
               image_url, author, tags, view_count, like_count, 
               is_featured, published_at, created_at
        FROM knowledge_articles
        WHERE id = :article_id AND is_active = 1
    """)
    
    result = db.execute(query, {"article_id": article_id})
    row = result.fetchone()
    
    if not row:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Increment view count
    update_query = text("UPDATE knowledge_articles SET view_count = COALESCE(view_count, 0) + 1 WHERE id = :article_id")
    db.execute(update_query, {"article_id": article_id})
    db.commit()
    
    return {
        "id": row.id,
        "title": row.title or "",
        "summary": row.summary or "",
        "content": row.content or "",
        "category": row.category or "",
        "article_type": row.article_type or "guide",
        "image_url": row.image_url,
        "author": row.author,
        "tags": row.tags,
        "view_count": (row.view_count or 0) + 1,
        "like_count": row.like_count or 0,
        "is_featured": bool(row.is_featured),
        "published_at": row.published_at.isoformat() if row.published_at else None,
        "created_at": row.created_at.isoformat() if row.created_at else None
    }

@router.post("/knowledge")
async def create_knowledge_article(
    article_data: KnowledgeArticleCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create a new knowledge article (admin only)"""
    if not HAS_SHOPPING_MODELS:
        raise HTTPException(status_code=503, detail="KnowledgeArticle model not available")
    
    # Use raw SQL to avoid ORM issues
    from sqlalchemy import text
    
    # Determine icon based on category if not provided
    icon_map = {
        'electronics': '📱',
        'fashion': '👗',
        'beauty': '✨',
        'home': '🏠',
        'guides': '📖'
    }
    icon = icon_map.get(article_data.category, "📄")
    
    insert_query = text("""
        INSERT INTO knowledge_articles (
            title, summary, content, category, article_type, 
            image_url, author, tags, icon, is_featured, is_active,
            published_at, created_by, created_at, updated_at
        )
        OUTPUT INSERTED.id, INSERTED.title, INSERTED.category
        VALUES (
            :title, :summary, :content, :category, :article_type,
            :image_url, :author, :tags, :icon, :is_featured, 1,
            GETDATE(), :created_by, GETDATE(), GETDATE()
        )
    """)
    
    result = db.execute(insert_query, {
        "title": article_data.title,
        "summary": article_data.summary or "",
        "content": article_data.content,
        "category": article_data.category,
        "article_type": article_data.article_type or "guide",
        "image_url": article_data.image_url,
        "author": article_data.author,
        "tags": article_data.tags,
        "icon": icon,
        "is_featured": 1 if article_data.is_featured else 0,
        "created_by": current_admin.id
    })
    
    row = result.fetchone()
    db.commit()
    
    return {
        "id": row.id,
        "title": row.title,
        "category": row.category
    }

@router.put("/knowledge/{article_id}")
async def update_knowledge_article(
    article_id: int,
    article_data: KnowledgeArticleUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update a knowledge article (admin only)"""
    if not HAS_SHOPPING_MODELS:
        raise HTTPException(status_code=503, detail="KnowledgeArticle model not available")
    
    # Use raw SQL to avoid ORM issues
    from sqlalchemy import text
    
    check_query = text("SELECT COUNT(*) FROM knowledge_articles WHERE id = :article_id")
    result = db.execute(check_query, {"article_id": article_id})
    if result.scalar() == 0:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Build update query dynamically
    updates = []
    params = {"article_id": article_id}
    
    if article_data.title is not None:
        updates.append("title = :title")
        params["title"] = article_data.title
    if article_data.summary is not None:
        updates.append("summary = :summary")
        params["summary"] = article_data.summary
    if article_data.content is not None:
        updates.append("content = :content")
        params["content"] = article_data.content
    if article_data.category is not None:
        updates.append("category = :category")
        params["category"] = article_data.category
    if article_data.article_type is not None:
        updates.append("article_type = :article_type")
        params["article_type"] = article_data.article_type
    if article_data.image_url is not None:
        updates.append("image_url = :image_url")
        params["image_url"] = article_data.image_url
    if article_data.author is not None:
        updates.append("author = :author")
        params["author"] = article_data.author
    if article_data.tags is not None:
        updates.append("tags = :tags")
        params["tags"] = article_data.tags
    if article_data.is_featured is not None:
        updates.append("is_featured = :is_featured")
        params["is_featured"] = 1 if article_data.is_featured else 0
    if article_data.is_active is not None:
        updates.append("is_active = :is_active")
        params["is_active"] = 1 if article_data.is_active else 0
    
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    updates.append("updated_at = GETDATE()")
    
    update_query = text(f"UPDATE knowledge_articles SET {', '.join(updates)} WHERE id = :article_id")
    db.execute(update_query, params)
    db.commit()
    
    # Get updated article
    select_query = text("SELECT id, title, category FROM knowledge_articles WHERE id = :article_id")
    result = db.execute(select_query, {"article_id": article_id})
    row = result.fetchone()
    
    return {
        "id": row.id,
        "title": row.title,
        "category": row.category
    }

@router.delete("/knowledge/{article_id}")
async def delete_knowledge_article(
    article_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete a knowledge article (admin only)"""
    if not HAS_SHOPPING_MODELS:
        raise HTTPException(status_code=503, detail="KnowledgeArticle model not available")
    
    # Use raw SQL to avoid ORM issues
    from sqlalchemy import text
    
    check_query = text("SELECT COUNT(*) FROM knowledge_articles WHERE id = :article_id")
    result = db.execute(check_query, {"article_id": article_id})
    if result.scalar() == 0:
        raise HTTPException(status_code=404, detail="Article not found")
    
    delete_query = text("DELETE FROM knowledge_articles WHERE id = :article_id")
    db.execute(delete_query, {"article_id": article_id})
    db.commit()
    
    return {"message": "Article deleted successfully"}

