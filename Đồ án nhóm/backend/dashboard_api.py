"""
Dashboard API - Real-time metrics and analytics for shop owners
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.product_tracking import ProductSnapshot, get_product_tracker
from backend.shop_analytics import get_shop_analytics
from backend.alert_system import get_alert_system
from backend.recommendation_engine import get_recommendation_engine

logger = logging.getLogger(__name__)


class DashboardAPI:
    """API for dashboard metrics and analytics"""
    
    def __init__(self):
        pass
    
    def get_dashboard_data(self, db: Session, shop_id: Optional[str] = None,
                          time_range: str = "30d") -> Dict[str, Any]:
        """
        Get comprehensive dashboard data for shop owners
        
        Returns:
            - Overview metrics
            - Product performance
            - Sentiment trends
            - Recent alerts
            - Top products
            - Issues summary
        """
        try:
            # Calculate time range
            days = self._parse_time_range(time_range)
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            # Get product snapshots
            query = db.query(ProductSnapshot).filter(
                ProductSnapshot.created_at >= cutoff_date
            )
            
            if shop_id:
                query = query.filter(ProductSnapshot.shop_id == shop_id)
            
            snapshots = query.order_by(ProductSnapshot.created_at.desc()).all()
            
            # Overview metrics
            overview = self._calculate_overview_metrics(snapshots)
            
            # Product performance
            product_performance = self._calculate_product_performance(snapshots)
            
            # Sentiment trends
            sentiment_trends = self._calculate_sentiment_trends(snapshots, days)
            
            # Recent alerts
            alert_system = get_alert_system()
            recent_alerts = alert_system.get_alerts(
                shop_id=shop_id,
                unacknowledged_only=True
            )[:10]  # Last 10 alerts
            
            # Top products
            top_products = self._get_top_products(snapshots)
            
            # Issues summary
            issues_summary = self._calculate_issues_summary(snapshots)
            
            return {
                "overview": overview,
                "product_performance": product_performance,
                "sentiment_trends": sentiment_trends,
                "recent_alerts": recent_alerts,
                "top_products": top_products,
                "issues_summary": issues_summary,
                "time_range": time_range,
                "generated_at": datetime.now().isoformat()
            }
        except Exception as e:
            logger.exception("Error getting dashboard data")
            return {"error": str(e)}
    
    def _parse_time_range(self, time_range: str) -> int:
        """Parse time range string to days"""
        if time_range == "7d":
            return 7
        elif time_range == "30d":
            return 30
        elif time_range == "90d":
            return 90
        elif time_range == "all":
            return 365
        else:
            return 30
    
    def _calculate_overview_metrics(self, snapshots: List[ProductSnapshot]) -> Dict[str, Any]:
        """Calculate overview metrics"""
        if not snapshots:
            return {
                "total_products": 0,
                "total_reviews": 0,
                "avg_rating": 0.0,
                "positive_rate": 0.0,
                "negative_rate": 0.0
            }
        
        # Get latest snapshot for each product
        product_latest = {}
        for snapshot in snapshots:
            item_id = snapshot.item_id
            if item_id not in product_latest:
                product_latest[item_id] = snapshot
            elif snapshot.created_at > product_latest[item_id].created_at:
                product_latest[item_id] = snapshot
        
        total_products = len(product_latest)
        total_reviews = sum(s.total_reviews for s in product_latest.values())
        
        ratings = [s.avg_rating for s in product_latest.values() if s.avg_rating]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0.0
        
        # Calculate sentiment rates
        total_positive = sum(
            s.sentiment_counts.get("positive", 0) if isinstance(s.sentiment_counts, dict) else 0
            for s in product_latest.values()
        )
        total_negative = sum(
            s.sentiment_counts.get("negative", 0) if isinstance(s.sentiment_counts, dict) else 0
            for s in product_latest.values()
        )
        total_sentiment = total_positive + total_negative
        
        positive_rate = (total_positive / total_sentiment * 100) if total_sentiment > 0 else 0.0
        negative_rate = (total_negative / total_sentiment * 100) if total_sentiment > 0 else 0.0
        
        return {
            "total_products": total_products,
            "total_reviews": total_reviews,
            "avg_rating": round(avg_rating, 2),
            "positive_rate": round(positive_rate, 2),
            "negative_rate": round(negative_rate, 2)
        }
    
    def _calculate_product_performance(self, snapshots: List[ProductSnapshot]) -> Dict[str, Any]:
        """Calculate product performance metrics"""
        if not snapshots:
            return {
                "high_performers": [],
                "low_performers": [],
                "improving": [],
                "declining": []
            }
        
        # Get latest for each product
        product_latest = {}
        product_history = {}
        
        for snapshot in snapshots:
            item_id = snapshot.item_id
            if item_id not in product_history:
                product_history[item_id] = []
            product_history[item_id].append(snapshot)
            
            if item_id not in product_latest:
                product_latest[item_id] = snapshot
            elif snapshot.created_at > product_latest[item_id].created_at:
                product_latest[item_id] = snapshot
        
        # High performers (rating >= 4.5)
        high_performers = [
            {
                "item_id": s.item_id,
                "product_url": s.product_url,
                "avg_rating": s.avg_rating,
                "total_reviews": s.total_reviews,
                "overall_score": s.overall_score
            }
            for s in product_latest.values()
            if s.avg_rating and s.avg_rating >= 4.5
        ]
        high_performers.sort(key=lambda x: x.get("avg_rating", 0), reverse=True)
        
        # Low performers (rating < 3.5)
        low_performers = [
            {
                "item_id": s.item_id,
                "product_url": s.product_url,
                "avg_rating": s.avg_rating,
                "total_reviews": s.total_reviews,
                "overall_score": s.overall_score
            }
            for s in product_latest.values()
            if s.avg_rating and s.avg_rating < 3.5
        ]
        low_performers.sort(key=lambda x: x.get("avg_rating", 0))
        
        # Improving (rating trend up)
        improving = []
        for item_id, history in product_history.items():
            if len(history) >= 2:
                history.sort(key=lambda x: x.created_at)
                first = history[0]
                last = history[-1]
                if first.avg_rating and last.avg_rating:
                    if last.avg_rating > first.avg_rating + 0.2:
                        improving.append({
                            "item_id": item_id,
                            "product_url": last.product_url,
                            "rating_change": round(last.avg_rating - first.avg_rating, 2),
                            "current_rating": last.avg_rating
                        })
        
        # Declining (rating trend down)
        declining = []
        for item_id, history in product_history.items():
            if len(history) >= 2:
                history.sort(key=lambda x: x.created_at)
                first = history[0]
                last = history[-1]
                if first.avg_rating and last.avg_rating:
                    if last.avg_rating < first.avg_rating - 0.2:
                        declining.append({
                            "item_id": item_id,
                            "product_url": last.product_url,
                            "rating_change": round(last.avg_rating - first.avg_rating, 2),
                            "current_rating": last.avg_rating
                        })
        
        return {
            "high_performers": high_performers[:10],
            "low_performers": low_performers[:10],
            "improving": improving[:10],
            "declining": declining[:10]
        }
    
    def _calculate_sentiment_trends(self, snapshots: List[ProductSnapshot], days: int) -> Dict[str, Any]:
        """Calculate sentiment trends over time"""
        if not snapshots:
            return {
                "daily": [],
                "trend": "stable"
            }
        
        # Group by date
        daily_sentiment = {}
        for snapshot in snapshots:
            date_key = snapshot.created_at.date().isoformat() if snapshot.created_at else None
            if not date_key:
                continue
            
            if date_key not in daily_sentiment:
                daily_sentiment[date_key] = {
                    "positive": 0,
                    "negative": 0,
                    "neutral": 0,
                    "total": 0
                }
            
            if isinstance(snapshot.sentiment_counts, dict):
                daily_sentiment[date_key]["positive"] += snapshot.sentiment_counts.get("positive", 0)
                daily_sentiment[date_key]["negative"] += snapshot.sentiment_counts.get("negative", 0)
                daily_sentiment[date_key]["neutral"] += snapshot.sentiment_counts.get("neutral", 0)
                daily_sentiment[date_key]["total"] += snapshot.sentiment_counts.get("positive", 0) + \
                                                      snapshot.sentiment_counts.get("negative", 0) + \
                                                      snapshot.sentiment_counts.get("neutral", 0)
        
        # Convert to list and calculate percentages
        daily_list = []
        for date_key in sorted(daily_sentiment.keys()):
            data = daily_sentiment[date_key]
            total = data["total"]
            if total > 0:
                daily_list.append({
                    "date": date_key,
                    "positive": data["positive"],
                    "negative": data["negative"],
                    "neutral": data["neutral"],
                    "positive_pct": round((data["positive"] / total) * 100, 2),
                    "negative_pct": round((data["negative"] / total) * 100, 2)
                })
        
        # Calculate trend
        if len(daily_list) >= 2:
            first_half = daily_list[:len(daily_list)//2]
            second_half = daily_list[len(daily_list)//2:]
            avg_first = sum(d["positive_pct"] for d in first_half) / len(first_half) if first_half else 0
            avg_second = sum(d["positive_pct"] for d in second_half) / len(second_half) if second_half else 0
            diff = avg_second - avg_first
            if abs(diff) < 5:
                trend = "stable"
            elif diff > 0:
                trend = "improving"
            else:
                trend = "declining"
        else:
            trend = "insufficient_data"
        
        return {
            "daily": daily_list,
            "trend": trend
        }
    
    def _get_top_products(self, snapshots: List[ProductSnapshot], limit: int = 10) -> List[Dict[str, Any]]:
        """Get top performing products"""
        if not snapshots:
            return []
        
        # Get latest for each product
        product_latest = {}
        for snapshot in snapshots:
            item_id = snapshot.item_id
            if item_id not in product_latest:
                product_latest[item_id] = snapshot
            elif snapshot.created_at > product_latest[item_id].created_at:
                product_latest[item_id] = snapshot
        
        # Sort by overall score or rating
        top_products = [
            {
                "item_id": s.item_id,
                "product_url": s.product_url,
                "avg_rating": s.avg_rating,
                "total_reviews": s.total_reviews,
                "overall_score": s.overall_score,
                "recommendation": s.recommendation_verdict
            }
            for s in product_latest.values()
            if s.overall_score is not None
        ]
        
        top_products.sort(key=lambda x: x.get("overall_score", 0), reverse=True)
        return top_products[:limit]
    
    def _calculate_issues_summary(self, snapshots: List[ProductSnapshot]) -> Dict[str, Any]:
        """Calculate summary of issues"""
        if not snapshots:
            return {
                "low_rating_count": 0,
                "high_negative_count": 0,
                "total_issues": 0
            }
        
        # Get latest for each product
        product_latest = {}
        for snapshot in snapshots:
            item_id = snapshot.item_id
            if item_id not in product_latest:
                product_latest[item_id] = snapshot
            elif snapshot.created_at > product_latest[item_id].created_at:
                product_latest[item_id] = snapshot
        
        low_rating_count = sum(
            1 for s in product_latest.values()
            if s.avg_rating and s.avg_rating < 3.5
        )
        
        high_negative_count = sum(
            1 for s in product_latest.values()
            if isinstance(s.sentiment_percentages, dict) and
            s.sentiment_percentages.get("negative", 0) >= 30
        )
        
        return {
            "low_rating_count": low_rating_count,
            "high_negative_count": high_negative_count,
            "total_issues": low_rating_count + high_negative_count
        }


# Singleton instance
_dashboard_api = None

def get_dashboard_api() -> DashboardAPI:
    """Get singleton instance"""
    global _dashboard_api
    if _dashboard_api is None:
        _dashboard_api = DashboardAPI()
    return _dashboard_api

