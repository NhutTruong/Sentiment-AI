"""
Advanced Analytics Service
Provides comprehensive analytics and insights
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, extract, and_, or_
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from collections import defaultdict
import logging

from backend.models import SentimentHistory, User, Complaint
from backend.cache_service import get_cache_service

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Comprehensive analytics service"""
    
    def __init__(self, db: Session):
        self.db = db
        self.cache = get_cache_service()
    
    def get_dashboard_stats(
        self,
        user_id: Optional[int],
        days: int = 30,
        use_cache: bool = True
    ) -> Dict:
        """
        Get comprehensive dashboard statistics
        """
        cache_key = f"dashboard_stats:{user_id}:{days}"
        
        if use_cache:
            cached = self.cache.get(cache_key)
            if cached:
                return cached
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Base query filter
        base_filter = [SentimentHistory.created_at >= start_date]
        if user_id:
            base_filter.append(SentimentHistory.user_id == user_id)
        
        # 1. Summary Statistics
        summary = self.db.query(
            func.count(SentimentHistory.id).label('total_analyses'),
            func.avg(SentimentHistory.score).label('avg_score'),
            func.sum(func.cast(SentimentHistory.is_positive, func.Integer)).label('positive_count')
        ).filter(and_(*base_filter)).first()
        
        # 2. Daily Trends
        daily_trends = self.db.query(
            func.date(SentimentHistory.created_at).label('date'),
            func.count(SentimentHistory.id).label('count'),
            func.avg(SentimentHistory.score).label('avg_score'),
            func.sum(func.cast(SentimentHistory.is_positive, func.Integer)).label('positive_count')
        ).filter(
            and_(*base_filter)
        ).group_by(
            func.date(SentimentHistory.created_at)
        ).order_by('date').all()
        
        # 3. Platform Distribution (if platform field exists)
        # Note: Platform field may not exist in SentimentHistory model
        # If it doesn't exist, return empty list
        try:
            platform_stats = self.db.query(
                SentimentHistory.platform,
                func.count(SentimentHistory.id).label('count'),
                func.avg(SentimentHistory.score).label('avg_score')
            ).filter(
                and_(*base_filter)
            ).group_by(SentimentHistory.platform).all()
        except AttributeError:
            # Platform field doesn't exist, return empty
            platform_stats = []
        
        # 4. Sentiment Distribution
        sentiment_dist = self.db.query(
            SentimentHistory.is_positive,
            func.count(SentimentHistory.id).label('count')
        ).filter(
            and_(*base_filter)
        ).group_by(SentimentHistory.is_positive).all()
        
        # 5. Score Distribution (buckets)
        score_buckets = self.db.query(
            (func.floor(SentimentHistory.score * 10) / 10.0).label('bucket'),
            func.count(SentimentHistory.id).label('count')
        ).filter(
            and_(*base_filter)
        ).group_by('bucket').order_by('bucket').all()
        
        # Calculate percentages
        total = summary.total_analyses or 0
        positive_count = summary.positive_count or 0
        negative_count = total - positive_count
        
        result = {
            "summary": {
                "total_analyses": total,
                "avg_sentiment_score": float(summary.avg_score or 0),
                "positive_count": positive_count,
                "negative_count": negative_count,
                "positive_percentage": (positive_count / total * 100) if total > 0 else 0,
                "negative_percentage": (negative_count / total * 100) if total > 0 else 0,
                "platform_count": len(platform_stats)
            },
            "trends": [
                {
                    "date": trend.date.isoformat(),
                    "count": trend.count,
                    "avg_score": float(trend.avg_score or 0),
                    "positive_count": trend.positive_count or 0
                }
                for trend in daily_trends
            ],
            "platforms": [
                {
                    "platform": stat.platform or "unknown",
                    "count": stat.count,
                    "avg_score": float(stat.avg_score or 0)
                }
                for stat in platform_stats
            ],
            "sentiment_distribution": {
                "positive": next((s.count for s in sentiment_dist if s.is_positive), 0),
                "negative": next((s.count for s in sentiment_dist if not s.is_positive), 0),
                "neutral": next((s.count for s in sentiment_dist if s.is_positive is None), 0)
            },
            "score_distribution": [
                {
                    "bucket": float(bucket.bucket),
                    "count": bucket.count
                }
                for bucket in score_buckets
            ]
        }
        
        # Cache for 5 minutes
        if use_cache:
            self.cache.set(cache_key, result, expire=300)
        
        return result
    
    def get_user_insights(self, user_id: int, days: int = 30) -> Dict:
        """Get personalized insights for user"""
        stats = self.get_dashboard_stats(user_id, days)
        
        insights = []
        
        # Insight 1: Trend analysis
        if len(stats["trends"]) >= 7:
            recent_avg = sum(t["avg_score"] for t in stats["trends"][-7:]) / 7
            older_avg = sum(t["avg_score"] for t in stats["trends"][:-7]) / (len(stats["trends"]) - 7) if len(stats["trends"]) > 7 else recent_avg
            
            if recent_avg > older_avg * 1.1:
                insights.append({
                    "type": "positive",
                    "title": "Sentiment đang cải thiện",
                    "message": f"Sentiment score tăng {((recent_avg - older_avg) / older_avg * 100):.1f}% trong 7 ngày qua"
                })
            elif recent_avg < older_avg * 0.9:
                insights.append({
                    "type": "warning",
                    "title": "Sentiment đang giảm",
                    "message": f"Sentiment score giảm {((older_avg - recent_avg) / older_avg * 100):.1f}% trong 7 ngày qua"
                })
        
        # Insight 2: Platform analysis
        if stats["platforms"]:
            top_platform = max(stats["platforms"], key=lambda x: x["count"])
            insights.append({
                "type": "info",
                "title": f"{top_platform['platform']} là platform chính",
                "message": f"{top_platform['count']} analyses từ {top_platform['platform']}"
            })
        
        # Insight 3: Activity level
        total = stats["summary"]["total_analyses"]
        if total > 100:
            insights.append({
                "type": "success",
                "title": "Hoạt động tích cực",
                "message": f"Bạn đã phân tích {total} văn bản trong {days} ngày qua"
            })
        
        return {
            "insights": insights,
            "stats": stats
        }


def get_analytics_service(db: Session) -> AnalyticsService:
    """Factory function"""
    return AnalyticsService(db)

