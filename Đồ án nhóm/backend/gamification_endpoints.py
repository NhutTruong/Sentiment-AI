"""
Gamification API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
import logging

from backend.db import get_db
from backend.auth import get_current_user
from backend.models import User
from backend.gamification_service import GamificationService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/gamification", tags=["gamification"])


class AnalysisActionRequest(BaseModel):
    reviews_count: Optional[int] = 1


class ComparisonActionRequest(BaseModel):
    product_count: Optional[int] = 2


class ExportActionRequest(BaseModel):
    report_type: Optional[str] = None


class ShareActionRequest(BaseModel):
    content_type: Optional[str] = None


@router.get("/stats")
async def get_gamification_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user gamification statistics"""
    try:
        service = GamificationService(db)
        stats = service.get_user_stats(current_user.id)
        return stats
    except Exception as e:
        logger.error(f"Error getting gamification stats: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/achievements")
async def get_user_achievements(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all achievements with user progress"""
    try:
        service = GamificationService(db)
        achievements = service.get_user_achievements(current_user.id)
        return {"achievements": achievements}
    except Exception as e:
        logger.error(f"Error getting achievements: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/leaderboard")
async def get_leaderboard(
    time_range: str = "all_time",  # all_time, weekly, monthly
    limit: int = 100,
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get leaderboard"""
    if time_range not in ["all_time", "weekly", "monthly"]:
        raise HTTPException(status_code=400, detail="Invalid time_range. Must be 'all_time', 'weekly', or 'monthly'")
    
    try:
        service = GamificationService(db)
        leaderboard = service.get_leaderboard(time_range, limit)
        return {"leaderboard": leaderboard}
    except Exception as e:
        logger.error(f"Error getting leaderboard: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/actions/login")
async def record_login(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Record user login"""
    try:
        service = GamificationService(db)
        service.record_login(current_user.id)
        return {"message": "Login recorded"}
    except Exception as e:
        logger.error(f"Error recording login: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/actions/analysis")
async def record_analysis(
    request: AnalysisActionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Record analysis activity"""
    try:
        service = GamificationService(db)
        service.record_analysis(current_user.id, request.reviews_count or 1)
        return {"message": "Analysis recorded"}
    except Exception as e:
        logger.error(f"Error recording analysis: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/actions/comparison")
async def record_comparison(
    request: ComparisonActionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Record product comparison"""
    try:
        service = GamificationService(db)
        service.record_comparison(current_user.id)
        return {"message": "Comparison recorded"}
    except Exception as e:
        logger.error(f"Error recording comparison: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/actions/export")
async def record_export(
    request: ExportActionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Record report export"""
    try:
        service = GamificationService(db)
        service.record_export(current_user.id)
        return {"message": "Export recorded"}
    except Exception as e:
        logger.error(f"Error recording export: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/actions/share")
async def record_share(
    request: ShareActionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Record sharing activity"""
    try:
        service = GamificationService(db)
        service.record_share(current_user.id)
        return {"message": "Share recorded"}
    except Exception as e:
        logger.error(f"Error recording share: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

