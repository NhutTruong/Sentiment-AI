"""
Analytics Endpoints
Provides comprehensive analytics and dashboard data
"""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import logging

from backend.db import get_db
from backend.auth import get_current_user, get_current_user_optional
from backend.models import User
from backend.analytics_service import get_analytics_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/dashboard")
async def get_dashboard_stats(
    days: int = Query(30, ge=1, le=365),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive dashboard statistics
    
    - **days**: Number of days to analyze (1-365)
    - Returns summary, trends, platform distribution, and insights
    """
    try:
        analytics = get_analytics_service(db)
        user_id = current_user.id if current_user else None
        
        stats = analytics.get_dashboard_stats(user_id, days)
        
        return {
            "success": True,
            "data": stats,
            "period_days": days
        }
    except Exception as e:
        logger.exception("Dashboard stats error")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights")
async def get_user_insights(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get personalized insights for authenticated user
    """
    try:
        analytics = get_analytics_service(db)
        insights = analytics.get_user_insights(current_user.id, days)
        
        return {
            "success": True,
            "data": insights
        }
    except Exception as e:
        logger.exception("User insights error")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trends")
async def get_trends(
    days: int = Query(30, ge=1, le=365),
    metric: str = Query("sentiment", regex="^(sentiment|count|positive)$"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Get trend data for charts
    
    - **days**: Number of days
    - **metric**: sentiment, count, or positive
    """
    try:
        analytics = get_analytics_service(db)
        user_id = current_user.id if current_user else None
        
        stats = analytics.get_dashboard_stats(user_id, days)
        
        trends = stats.get("trends", [])
        
        if metric == "sentiment":
            data = [{"date": t["date"], "value": t["avg_score"]} for t in trends]
        elif metric == "count":
            data = [{"date": t["date"], "value": t["count"]} for t in trends]
        else:  # positive
            data = [{"date": t["date"], "value": t["positive_count"]} for t in trends]
        
        return {
            "success": True,
            "metric": metric,
            "data": data
        }
    except Exception as e:
        logger.exception("Trends error")
        raise HTTPException(status_code=500, detail=str(e))

