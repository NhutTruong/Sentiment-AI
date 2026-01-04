"""
History Endpoints
API endpoints for viewing sentiment analysis history
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date, Integer

from backend.db import get_db
from backend.models import SentimentHistory, User
from backend.auth import get_current_user, get_current_admin
from backend.schemas import SentimentHistoryOut
from backend.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/history", tags=["History"])


@router.get("/sentiment", response_model=List[SentimentHistoryOut])
async def get_sentiment_history(
    limit: int = Query(50, ge=1, le=1000),  # Increased max limit
    offset: int = Query(0, ge=0),
    engine: Optional[str] = Query(None),
    is_positive: Optional[bool] = Query(None),
    start_date: Optional[str] = Query(None, description="Start date in ISO format (YYYY-MM-DDTHH:MM:SS)"),
    end_date: Optional[str] = Query(None, description="End date in ISO format (YYYY-MM-DDTHH:MM:SS)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current user's sentiment analysis history
    
    - **limit**: Number of results to return (1-500)
    - **offset**: Number of results to skip
    - **engine**: Filter by engine (phobert, bilstm, sklearn_clf)
    - **is_positive**: Filter by sentiment (true for positive, false for negative)
    - **start_date**: Filter from this date
    - **end_date**: Filter until this date
    """
    query = db.query(SentimentHistory).filter(SentimentHistory.user_id == current_user.id)
    
    if engine:
        query = query.filter(SentimentHistory.engine == engine)
    
    if is_positive is not None:
        query = query.filter(SentimentHistory.is_positive == is_positive)
    
    if start_date:
        try:
            # Parse ISO format string to datetime
            from datetime import datetime
            if isinstance(start_date, str):
                # Try parsing ISO format
                try:
                    start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                except:
                    # Fallback: try parsing without timezone
                    start_dt = datetime.fromisoformat(start_date)
            else:
                start_dt = start_date
            query = query.filter(SentimentHistory.created_at >= start_dt)
        except Exception as e:
            logger.warning(f"Error parsing start_date: {e}")
    
    if end_date:
        try:
            # Parse ISO format string to datetime
            from datetime import datetime
            if isinstance(end_date, str):
                # Try parsing ISO format
                try:
                    end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                except:
                    # Fallback: try parsing without timezone
                    end_dt = datetime.fromisoformat(end_date)
            else:
                end_dt = end_date
            query = query.filter(SentimentHistory.created_at <= end_dt)
        except Exception as e:
            logger.warning(f"Error parsing end_date: {e}")
    
    # Get total count
    total = query.count()
    
    # Get paginated results
    histories = query.order_by(SentimentHistory.created_at.desc()).offset(offset).limit(limit).all()
    
    # Convert to response format
    result = []
    for history in histories:
        # Ensure text is properly encoded as UTF-8 string
        text = history.text if history.text else ""
        text_preview = history.text_preview if history.text_preview else ""
        
        # Normalize and ensure UTF-8 encoding
        def normalize_utf8(s):
            if s is None:
                return ""
            # If bytes, decode
            if isinstance(s, bytes):
                s = s.decode('utf-8', errors='replace')
            # Convert to string and ensure UTF-8
            s = str(s)
            # Normalize Unicode (NFC form)
            import unicodedata
            try:
                s = unicodedata.normalize('NFC', s)
            except:
                pass
            # Re-encode and decode to ensure valid UTF-8
            try:
                s = s.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
            except:
                # Fallback: replace invalid characters
                s = s.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
            return s
        
        text = normalize_utf8(text)
        text_preview = normalize_utf8(text_preview)
        
        # Also normalize other string fields
        verdict = normalize_utf8(history.verdict) if history.verdict else None
        sentiment_category = normalize_utf8(history.sentiment_category) if history.sentiment_category else None
        confidence_level = normalize_utf8(history.confidence_level) if history.confidence_level else None
        label = normalize_utf8(history.label) if history.label else None
        
        history_dict = {
            "id": history.id,
            "user_id": history.user_id,
            "text": text,
            "text_preview": text_preview,
            "label": label,
            "score": history.score,
            "verdict": verdict,
            "engine": history.engine,
            "sentiment_category": sentiment_category,
            "confidence_level": confidence_level,
            "is_positive": history.is_positive,
            "result_data": history.result_data,
            "created_at": history.created_at.isoformat() if history.created_at else None
        }
        result.append(history_dict)
    
    return result


@router.get("/sentiment/stats")
async def get_sentiment_history_stats(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get statistics about user's sentiment analysis history
    
    - **days**: Number of days to include in statistics (1-365)
    """
    from datetime import timedelta
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Total analyses
    total = db.query(func.count(SentimentHistory.id)).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date
    ).scalar() or 0
    
    # Positive vs Negative
    positive_count = db.query(func.count(SentimentHistory.id)).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date,
        SentimentHistory.is_positive == True
    ).scalar() or 0
    
    negative_count = db.query(func.count(SentimentHistory.id)).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date,
        SentimentHistory.is_positive == False
    ).scalar() or 0
    
    # By engine
    engine_stats = db.query(
        SentimentHistory.engine,
        func.count(SentimentHistory.id).label("count")
    ).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date
    ).group_by(SentimentHistory.engine).all()
    
    # By day - Use CAST for SQL Server compatibility
    daily_stats = db.query(
        cast(SentimentHistory.created_at, Date).label("date"),
        func.count(SentimentHistory.id).label("count")
    ).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date
    ).group_by(cast(SentimentHistory.created_at, Date)).order_by("date").all()
    
    # Neutral count
    neutral_count = total - positive_count - negative_count
    
    # Analysis types from result_data
    analysis_types = {}
    type_query = db.query(SentimentHistory.result_data).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date,
        SentimentHistory.result_data.isnot(None)
    ).all()
    
    for row in type_query:
        try:
            import json
            result_data = json.loads(row[0]) if row[0] else {}
            analysis_type = result_data.get("analysis_type", "single")
            analysis_types[analysis_type] = analysis_types.get(analysis_type, 0) + 1
        except:
            analysis_types["single"] = analysis_types.get("single", 0) + 1
    
    # Average score
    avg_score_query = db.query(func.avg(SentimentHistory.score)).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date,
        SentimentHistory.score.isnot(None)
    ).scalar()
    avg_score = float(avg_score_query) if avg_score_query else 0
    
    return {
        "total_analyses": total,
        "period_days": days,
        "positive_count": positive_count,
        "negative_count": negative_count,
        "neutral_count": neutral_count,
        "positive_percentage": round((positive_count / total * 100) if total > 0 else 0, 2),
        "negative_percentage": round((negative_count / total * 100) if total > 0 else 0, 2),
        "neutral_percentage": round((neutral_count / total * 100) if total > 0 else 0, 2),
        "average_score": round(avg_score, 3),
        "by_engine": {row[0]: row[1] for row in engine_stats},
        "by_analysis_type": analysis_types,
        "by_day": [
            {"date": str(row[0]), "count": row[1]} 
            for row in daily_stats
        ]
    }


@router.delete("/sentiment/{history_id}")
async def delete_sentiment_history(
    history_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a sentiment analysis history entry (only own entries)
    """
    history = db.query(SentimentHistory).filter(
        SentimentHistory.id == history_id,
        SentimentHistory.user_id == current_user.id
    ).first()
    
    if not history:
        raise HTTPException(status_code=404, detail="History entry not found")
    
    db.delete(history)
    db.commit()
    
    return {"message": "History entry deleted successfully"}


@router.delete("/sentiment")
async def clear_sentiment_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Clear all sentiment analysis history for current user
    """
    deleted = db.query(SentimentHistory).filter(
        SentimentHistory.user_id == current_user.id
    ).delete()
    
    db.commit()
    
    return {"message": f"Deleted {deleted} history entries"}


@router.get("/dashboard")
async def get_dashboard_stats(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive dashboard statistics from sentiment history
    Includes all analysis types: single, advanced, shopee, batch
    """
    from datetime import timedelta
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Base query
    base_query = db.query(SentimentHistory).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date
    )
    
    # Total analyses
    total = base_query.count()
    
    # Sentiment distribution
    positive_count = base_query.filter(SentimentHistory.is_positive == True).count()
    negative_count = base_query.filter(SentimentHistory.is_positive == False).count()
    neutral_count = total - positive_count - negative_count
    
    # Analysis types breakdown
    analysis_types = {"single": 0, "advanced": 0, "shopee": 0, "batch": 0}
    type_query = db.query(SentimentHistory.result_data).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date,
        SentimentHistory.result_data.isnot(None)
    ).all()
    
    for row in type_query:
        try:
            import json
            result_data = json.loads(row[0]) if row[0] else {}
            analysis_type = result_data.get("analysis_type", "single")
            if analysis_type in analysis_types:
                analysis_types[analysis_type] += 1
            else:
                analysis_types["single"] += 1
        except:
            analysis_types["single"] += 1
    
    # By engine
    engine_stats = db.query(
        SentimentHistory.engine,
        func.count(SentimentHistory.id).label("count")
    ).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date
    ).group_by(SentimentHistory.engine).all()
    
    # Daily trend - simplified for SQL Server compatibility
    daily_stats = db.query(
        cast(SentimentHistory.created_at, Date).label("date"),
        func.count(SentimentHistory.id).label("count")
    ).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date
    ).group_by(cast(SentimentHistory.created_at, Date)).order_by("date").all()
    
    # Get positive/negative counts per day separately
    daily_positive = db.query(
        cast(SentimentHistory.created_at, Date).label("date"),
        func.count(SentimentHistory.id).label("count")
    ).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date,
        SentimentHistory.is_positive == True
    ).group_by(cast(SentimentHistory.created_at, Date)).all()
    
    daily_negative = db.query(
        cast(SentimentHistory.created_at, Date).label("date"),
        func.count(SentimentHistory.id).label("count")
    ).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date,
        SentimentHistory.is_positive == False
    ).group_by(cast(SentimentHistory.created_at, Date)).all()
    
    # Merge daily stats
    daily_dict = {str(row[0]): {"total": row[1], "positive": 0, "negative": 0} for row in daily_stats}
    for row in daily_positive:
        date_str = str(row[0])
        if date_str in daily_dict:
            daily_dict[date_str]["positive"] = row[1]
    for row in daily_negative:
        date_str = str(row[0])
        if date_str in daily_dict:
            daily_dict[date_str]["negative"] = row[1]
    
    # Average scores
    avg_score = db.query(func.avg(SentimentHistory.score)).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date,
        SentimentHistory.score.isnot(None)
    ).scalar()
    
    avg_positive_score = db.query(func.avg(SentimentHistory.score)).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date,
        SentimentHistory.is_positive == True,
        SentimentHistory.score.isnot(None)
    ).scalar()
    
    avg_negative_score = db.query(func.avg(SentimentHistory.score)).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= start_date,
        SentimentHistory.is_positive == False,
        SentimentHistory.score.isnot(None)
    ).scalar()
    
    # Recent activity (last 7 days)
    recent_days = 7
    recent_start = datetime.utcnow() - timedelta(days=recent_days)
    recent_count = db.query(func.count(SentimentHistory.id)).filter(
        SentimentHistory.user_id == current_user.id,
        SentimentHistory.created_at >= recent_start
    ).scalar() or 0
    
    return {
        "overview": {
            "total_analyses": total,
            "period_days": days,
            "recent_analyses": recent_count,
            "average_per_day": round(total / days, 2) if days > 0 else 0
        },
        "sentiment": {
            "positive": positive_count,
            "negative": negative_count,
            "neutral": neutral_count,
            "positive_percentage": round((positive_count / total * 100) if total > 0 else 0, 2),
            "negative_percentage": round((negative_count / total * 100) if total > 0 else 0, 2),
            "neutral_percentage": round((neutral_count / total * 100) if total > 0 else 0, 2)
        },
        "scores": {
            "average": round(float(avg_score), 3) if avg_score else 0,
            "average_positive": round(float(avg_positive_score), 3) if avg_positive_score else 0,
            "average_negative": round(float(avg_negative_score), 3) if avg_negative_score else 0
        },
        "by_analysis_type": analysis_types,
        "by_engine": {row[0]: row[1] for row in engine_stats},
        "daily_trend": [
            {
                "date": date_str,
                "total": data["total"],
                "positive": data["positive"],
                "negative": data["negative"]
            }
            for date_str, data in sorted(daily_dict.items())
        ]
    }


def register_history_endpoints(app):
    """Register history endpoints with the FastAPI app"""
    app.include_router(router)

