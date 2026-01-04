"""
Activity Log Endpoints
API endpoints for viewing user activity logs
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import ActivityLog, User
from backend.auth import get_current_user, get_current_admin
from backend.activity_logging import ActivityLogger
from backend.schemas import ActivityLogOut, ActivityStatsOut
from backend.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/activities", tags=["Activities"])


@router.get("/me", response_model=list[ActivityLogOut])
async def get_my_activities(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    activity_type: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current user's activity logs
    
    - **limit**: Number of activities to return (1-1000)
    - **offset**: Number of activities to skip
    - **activity_type**: Filter by activity type
    - **start_date**: Filter activities from this date
    - **end_date**: Filter activities until this date
    """
    activities, total = ActivityLogger.get_user_activities(
        db=db,
        user_id=current_user.id,
        limit=limit,
        offset=offset,
        activity_type=activity_type,
        start_date=start_date,
        end_date=end_date
    )
    
    # Convert datetime to string for Pydantic schema
    result = []
    for activity in activities:
        activity_dict = {
            "id": activity.id,
            "user_id": activity.user_id,
            "activity_type": activity.activity_type,
            "endpoint": activity.endpoint,
            "method": activity.method,
            "request_data": activity.request_data,
            "response_status": activity.response_status,
            "ip_address": activity.ip_address,
            "user_agent": activity.user_agent,
            "duration_ms": activity.duration_ms,
            "created_at": activity.created_at.isoformat() if activity.created_at else None
        }
        result.append(activity_dict)
    
    return result


@router.get("/me/stats", response_model=ActivityStatsOut)
async def get_my_activity_stats(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current user's activity statistics
    
    - **days**: Number of days to include in statistics (1-365)
    """
    stats = ActivityLogger.get_activity_stats(
        db=db,
        user_id=current_user.id,
        days=days
    )
    
    return stats


@router.get("/user/{user_id}", response_model=list[ActivityLogOut])
async def get_user_activities(
    user_id: int,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    activity_type: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Get activity logs for a specific user (Admin only)
    
    - **user_id**: ID of the user
    - **limit**: Number of activities to return (1-1000)
    - **offset**: Number of activities to skip
    - **activity_type**: Filter by activity type
    - **start_date**: Filter activities from this date
    - **end_date**: Filter activities until this date
    """
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    activities, total = ActivityLogger.get_user_activities(
        db=db,
        user_id=user_id,
        limit=limit,
        offset=offset,
        activity_type=activity_type,
        start_date=start_date,
        end_date=end_date
    )
    
    # Convert datetime to string for Pydantic schema
    result = []
    for activity in activities:
        activity_dict = {
            "id": activity.id,
            "user_id": activity.user_id,
            "activity_type": activity.activity_type,
            "endpoint": activity.endpoint,
            "method": activity.method,
            "request_data": activity.request_data,
            "response_status": activity.response_status,
            "ip_address": activity.ip_address,
            "user_agent": activity.user_agent,
            "duration_ms": activity.duration_ms,
            "created_at": activity.created_at.isoformat() if activity.created_at else None
        }
        result.append(activity_dict)
    
    return result


@router.get("/user/{user_id}/stats", response_model=ActivityStatsOut)
async def get_user_activity_stats(
    user_id: int,
    days: int = Query(30, ge=1, le=365),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Get activity statistics for a specific user (Admin only)
    
    - **user_id**: ID of the user
    - **days**: Number of days to include in statistics (1-365)
    """
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    stats = ActivityLogger.get_activity_stats(
        db=db,
        user_id=user_id,
        days=days
    )
    
    return stats


def register_activity_endpoints(app):
    """Register activity endpoints with the FastAPI app"""
    app.include_router(router)

