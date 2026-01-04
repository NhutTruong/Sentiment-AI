"""
Shopping Support API Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from backend.db import get_db
from backend.auth import get_current_user_optional
from backend.models import User
import logging

logger = logging.getLogger(__name__)

# Import ShoppingArticle with error handling
try:
    from backend.models import ShoppingArticle
    HAS_SHOPPING_ARTICLE = True
except ImportError as e:
    HAS_SHOPPING_ARTICLE = False
    ShoppingArticle = None
    logger.warning(f"ShoppingArticle model not available: {e}")

# Import shopping support with error handling
try:
    from backend.shopping_support import get_crawler, CATEGORIES
    HAS_SHOPPING_SUPPORT = True
except ImportError as e:
    HAS_SHOPPING_SUPPORT = False
    CATEGORIES = {}
    logger.warning(f"Shopping support module not available: {e}")

router = APIRouter(prefix="/shopping", tags=["shopping"])


@router.get("/categories")
async def get_categories():
    """Get all available categories"""
    if not HAS_SHOPPING_SUPPORT:
        return {"categories": []}
    return {
        "categories": [
            {
                "id": cat_id,
                "name": cat_info["name"],
                "keywords": cat_info["keywords"]
            }
            for cat_id, cat_info in CATEGORIES.items()
        ]
    }


@router.get("/articles")
async def get_articles(
    category: Optional[str] = Query(None, description="Filter by category"),
    source: Optional[str] = Query(None, description="Filter by source"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """Get shopping articles"""
    if not HAS_SHOPPING_ARTICLE or ShoppingArticle is None:
        return {"total": 0, "articles": []}
    
    query = db.query(ShoppingArticle).filter(ShoppingArticle.is_active == True)
    
    if category:
        query = query.filter(ShoppingArticle.category == category)
    
    if source:
        query = query.filter(ShoppingArticle.source == source)
    
    total = query.count()
    articles = query.order_by(ShoppingArticle.published_date.desc(), ShoppingArticle.created_at.desc()).offset(offset).limit(limit).all()
    
    return {
        "total": total,
        "articles": [
            {
                "id": a.id,
                "title": a.title,
                "summary": a.summary,
                "content": a.content,
                "image_url": a.image_url,
                "source_url": a.source_url,
                "source": a.source,
                "category": a.category,
                "category_name": CATEGORIES.get(a.category, {}).get("name", a.category) if HAS_SHOPPING_SUPPORT else a.category,
                "published_date": a.published_date.isoformat() if a.published_date else None,
                "created_at": a.created_at.isoformat() if a.created_at else None,
                "view_count": a.view_count or 0
            }
            for a in articles
        ]
    }


@router.get("/articles/{article_id}")
async def get_article(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """Get a single article by ID"""
    if not HAS_SHOPPING_ARTICLE or ShoppingArticle is None:
        raise HTTPException(status_code=503, detail="ShoppingArticle model not available")
    
    article = db.query(ShoppingArticle).filter(
        ShoppingArticle.id == article_id,
        ShoppingArticle.is_active == True
    ).first()
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Increment view count
    article.view_count = (article.view_count or 0) + 1
    db.commit()
    
    return {
        "id": article.id,
        "title": article.title,
        "summary": article.summary,
        "content": article.content,
        "image_url": article.image_url,
        "source_url": article.source_url,
        "source": article.source,
        "category": article.category,
        "category_name": CATEGORIES.get(article.category, {}).get("name", article.category) if HAS_SHOPPING_SUPPORT else article.category,
        "published_date": article.published_date.isoformat() if article.published_date else None,
        "created_at": article.created_at.isoformat() if article.created_at else None,
        "view_count": article.view_count or 0
    }


@router.post("/articles/crawl")
async def crawl_articles(
    category: Optional[str] = Query(None, description="Category to crawl"),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """Crawl articles from trusted sources"""
    if not HAS_SHOPPING_SUPPORT:
        raise HTTPException(status_code=503, detail="Shopping support module not available. Please install dependencies: pip install beautifulsoup4 requests lxml")
    try:
        try:
            crawler = get_crawler()
        except ImportError as e:
            raise HTTPException(status_code=503, detail=f"Crawler dependencies not installed: {str(e)}. Please install: pip install beautifulsoup4 requests lxml")
        
        if category:
            if not HAS_SHOPPING_SUPPORT or category not in CATEGORIES:
                raise HTTPException(status_code=400, detail=f"Invalid category. Available: {list(CATEGORIES.keys())}")
            articles_data = crawler.crawl_category(category, limit=limit)
        else:
            # Crawl all categories
            articles_data = []
            if HAS_SHOPPING_SUPPORT and CATEGORIES:
                for cat in CATEGORIES.keys():
                    cat_articles = crawler.crawl_category(cat, limit=limit // len(CATEGORIES))
                    articles_data.extend(cat_articles)
        
        if not HAS_SHOPPING_ARTICLE or ShoppingArticle is None:
            raise HTTPException(status_code=503, detail="ShoppingArticle model not available")
        
        # Save to database
        saved_count = 0
        for article_data in articles_data:
            # Check if article already exists
            existing = db.query(ShoppingArticle).filter(
                ShoppingArticle.source_url == article_data.get("source_url")
            ).first()
            
            if existing:
                # Update existing article
                existing.title = article_data.get("title", existing.title)
                existing.summary = article_data.get("summary", existing.summary)
                existing.content = article_data.get("content", existing.content)
                existing.image_url = article_data.get("image_url", existing.image_url)
                existing.category = article_data.get("category", existing.category)
                if article_data.get("published_date"):
                    try:
                        existing.published_date = datetime.fromisoformat(article_data["published_date"].replace('Z', '+00:00'))
                    except:
                        pass
                db.commit()
            else:
                # Create new article
                new_article = ShoppingArticle(
                    title=article_data.get("title", ""),
                    summary=article_data.get("summary"),
                    content=article_data.get("content"),
                    image_url=article_data.get("image_url"),
                    source_url=article_data.get("source_url", ""),
                    source=article_data.get("source", "unknown"),
                    category=article_data.get("category", "guides"),
                    is_active=True
                )
                if article_data.get("published_date"):
                    try:
                        new_article.published_date = datetime.fromisoformat(article_data["published_date"].replace('Z', '+00:00'))
                    except:
                        pass
                
                db.add(new_article)
                db.commit()
                saved_count += 1
        
        return {
            "message": "Crawl completed",
            "crawled": len(articles_data),
            "saved": saved_count,
            "updated": len(articles_data) - saved_count
        }
    except Exception as e:
        logger.error(f"Error crawling articles: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error crawling articles: {str(e)}")


@router.get("/articles/search")
async def search_articles(
    q: str = Query("", description="Search query"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """Search articles"""
    if not HAS_SHOPPING_ARTICLE or ShoppingArticle is None:
        return {"query": q, "total": 0, "articles": []}
    
    if not q or not q.strip():
        return {"query": q, "total": 0, "articles": []}
    
    query = db.query(ShoppingArticle).filter(
        ShoppingArticle.is_active == True,
        (
            ShoppingArticle.title.contains(q.strip()) |
            ShoppingArticle.summary.contains(q.strip()) |
            ShoppingArticle.content.contains(q.strip())
        )
    )
    
    total = query.count()
    articles = query.order_by(ShoppingArticle.published_date.desc()).offset(offset).limit(limit).all()
    
    return {
        "query": q,
        "total": total,
        "articles": [
            {
                "id": a.id,
                "title": a.title,
                "summary": a.summary,
                "content": a.content[:500] if a.content else None,  # Truncate for search results
                "image_url": a.image_url,
                "source_url": a.source_url,
                "source": a.source,
                "category": a.category,
                "category_name": CATEGORIES.get(a.category, {}).get("name", a.category) if HAS_SHOPPING_SUPPORT else a.category,
                "published_date": a.published_date.isoformat() if a.published_date else None,
                "view_count": a.view_count or 0
            }
            for a in articles
        ]
    }

