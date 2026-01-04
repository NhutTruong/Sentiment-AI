"""
Product Tracking - Track product analysis over time
Store historical data and track trends
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.db import Base
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON
import json

logger = logging.getLogger(__name__)


class ProductSnapshot(Base):
    """Model for storing product analysis snapshots"""
    __tablename__ = "product_snapshots"
    
    id = Column(Integer, primary_key=True, index=True)
    product_url = Column(String(500), index=True, nullable=False)
    platform = Column(String(50), index=True)  # 'shopee', 'tiktok', etc.
    item_id = Column(String(100), index=True)
    shop_id = Column(String(100), index=True)
    
    # Analysis data
    total_reviews = Column(Integer, default=0)
    avg_rating = Column(Float)
    sentiment_counts = Column(JSON)  # {"positive": 10, "negative": 2, "neutral": 1}
    sentiment_percentages = Column(JSON)
    rating_distribution = Column(JSON)  # {1: 2, 2: 1, 3: 3, 4: 5, 5: 10}
    
    # Recommendation data
    overall_score = Column(Float)
    recommendation_verdict = Column(String(50))  # "Nên mua", "Có thể mua", etc.
    confidence = Column(Float)
    
    # Metadata
    analysis_data = Column(JSON)  # Full analysis data
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "product_url": self.product_url,
            "platform": self.platform,
            "item_id": self.item_id,
            "shop_id": self.shop_id,
            "total_reviews": self.total_reviews,
            "avg_rating": self.avg_rating,
            "sentiment_counts": self.sentiment_counts,
            "sentiment_percentages": self.sentiment_percentages,
            "rating_distribution": self.rating_distribution,
            "overall_score": self.overall_score,
            "recommendation_verdict": self.recommendation_verdict,
            "confidence": self.confidence,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class ProductTracker:
    """Track product analysis over time"""
    
    def __init__(self):
        pass
    
    def save_snapshot(self, db: Session, product_data: Dict[str, Any], 
                     recommendation: Optional[Dict[str, Any]] = None) -> ProductSnapshot:
        """Save a snapshot of product analysis"""
        try:
            snapshot = ProductSnapshot(
                product_url=product_data.get("product_url", ""),
                platform=product_data.get("platform", "shopee"),
                item_id=str(product_data.get("item_id", "")),
                shop_id=str(product_data.get("shop_id", "")),
                total_reviews=product_data.get("total_reviews", 0),
                avg_rating=product_data.get("avg_rating"),
                sentiment_counts=product_data.get("sentiment_counts", {}),
                sentiment_percentages=product_data.get("sentiment_percentages", {}),
                rating_distribution=product_data.get("rating_distribution", {}),
                overall_score=recommendation.get("overall_score") if recommendation else None,
                recommendation_verdict=recommendation.get("recommendation", {}).get("verdict") if recommendation else None,
                confidence=recommendation.get("confidence") if recommendation else None,
                analysis_data={
                    "product_data": product_data,
                    "recommendation": recommendation
                }
            )
            
            db.add(snapshot)
            db.commit()
            db.refresh(snapshot)
            
            logger.info(f"Saved snapshot for product {product_data.get('item_id')}")
            return snapshot
        except Exception as e:
            logger.exception("Error saving snapshot")
            db.rollback()
            raise
    
    def get_product_history(self, db: Session, product_url: Optional[str] = None,
                           item_id: Optional[str] = None, 
                           days: int = 30) -> List[Dict[str, Any]]:
        """Get product analysis history"""
        try:
            query = db.query(ProductSnapshot)
            
            if product_url:
                query = query.filter(ProductSnapshot.product_url == product_url)
            elif item_id:
                query = query.filter(ProductSnapshot.item_id == item_id)
            else:
                return []
            
            # Filter by date
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            query = query.filter(ProductSnapshot.created_at >= cutoff_date)
            query = query.order_by(ProductSnapshot.created_at.desc())
            
            snapshots = query.all()
            return [s.to_dict() for s in snapshots]
        except Exception as e:
            logger.exception("Error getting product history")
            return []
    
    def get_trends(self, db: Session, product_url: Optional[str] = None,
                   item_id: Optional[str] = None, days: int = 30) -> Dict[str, Any]:
        """Get trend analysis for a product"""
        try:
            history = self.get_product_history(db, product_url, item_id, days)
            
            if not history:
                return {"error": "No history data available"}
            
            # Calculate trends
            trends = {
                "rating_trend": self._calculate_rating_trend(history),
                "sentiment_trend": self._calculate_sentiment_trend(history),
                "review_count_trend": self._calculate_review_count_trend(history),
                "score_trend": self._calculate_score_trend(history),
                "data_points": len(history),
                "period_days": days
            }
            
            return trends
        except Exception as e:
            logger.exception("Error calculating trends")
            return {"error": str(e)}
    
    def _calculate_rating_trend(self, history: List[Dict[str, Any]]) -> str:
        """Calculate rating trend: 'improving', 'declining', 'stable'"""
        if len(history) < 2:
            return "insufficient_data"
        
        ratings = [h.get("avg_rating") for h in history if h.get("avg_rating")]
        if len(ratings) < 2:
            return "insufficient_data"
        
        first_half = ratings[:len(ratings)//2]
        second_half = ratings[len(ratings)//2:]
        
        avg_first = sum(first_half) / len(first_half)
        avg_second = sum(second_half) / len(second_half)
        
        diff = avg_second - avg_first
        if abs(diff) < 0.1:
            return "stable"
        elif diff > 0:
            return "improving"
        else:
            return "declining"
    
    def _calculate_sentiment_trend(self, history: List[Dict[str, Any]]) -> str:
        """Calculate sentiment trend"""
        if len(history) < 2:
            return "insufficient_data"
        
        positive_pcts = []
        for h in history:
            pct = h.get("sentiment_percentages", {})
            if isinstance(pct, dict):
                positive_pcts.append(pct.get("positive", 0))
        
        if len(positive_pcts) < 2:
            return "insufficient_data"
        
        first_half = positive_pcts[:len(positive_pcts)//2]
        second_half = positive_pcts[len(positive_pcts)//2:]
        
        avg_first = sum(first_half) / len(first_half)
        avg_second = sum(second_half) / len(second_half)
        
        diff = avg_second - avg_first
        if abs(diff) < 5:
            return "stable"
        elif diff > 0:
            return "improving"
        else:
            return "declining"
    
    def _calculate_review_count_trend(self, history: List[Dict[str, Any]]) -> str:
        """Calculate review count trend"""
        if len(history) < 2:
            return "insufficient_data"
        
        counts = [h.get("total_reviews", 0) for h in history]
        if counts[-1] > counts[0] * 1.1:
            return "growing"
        elif counts[-1] < counts[0] * 0.9:
            return "declining"
        else:
            return "stable"
    
    def _calculate_score_trend(self, history: List[Dict[str, Any]]) -> str:
        """Calculate overall score trend"""
        if len(history) < 2:
            return "insufficient_data"
        
        scores = [h.get("overall_score") for h in history if h.get("overall_score")]
        if len(scores) < 2:
            return "insufficient_data"
        
        first_half = scores[:len(scores)//2]
        second_half = scores[len(scores)//2:]
        
        avg_first = sum(first_half) / len(first_half)
        avg_second = sum(second_half) / len(second_half)
        
        diff = avg_second - avg_first
        if abs(diff) < 0.5:
            return "stable"
        elif diff > 0:
            return "improving"
        else:
            return "declining"


# Singleton instance
_product_tracker = None

def get_product_tracker() -> ProductTracker:
    """Get singleton instance"""
    global _product_tracker
    if _product_tracker is None:
        _product_tracker = ProductTracker()
    return _product_tracker

