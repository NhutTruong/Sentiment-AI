"""
Activity Logging Service
Logs user activities when they are authenticated
"""

import json
from typing import Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date
from fastapi import Request

from backend.models import ActivityLog, User
from backend.logging_config import get_logger

logger = get_logger(__name__)


class ActivityLogger:
    """Service for logging user activities"""
    
    # Activity types
    ACTIVITY_SENTIMENT = "sentiment_analysis"
    ACTIVITY_PRODUCT_ANALYSIS = "product_analysis"
    ACTIVITY_SHOPEE_ANALYSIS = "shopee_analysis"
    ACTIVITY_EXPORT = "export"
    ACTIVITY_BATCH_ANALYSIS = "batch_analysis"
    ACTIVITY_COMPARISON = "product_comparison"
    ACTIVITY_CHATBOT = "chatbot_query"
    ACTIVITY_CRAWL = "crawl"
    ACTIVITY_LOGIN = "login"
    ACTIVITY_REGISTER = "register"
    ACTIVITY_VIEW_DASHBOARD = "view_dashboard"
    ACTIVITY_VIEW_REPORT = "view_report"
    ACTIVITY_OTHER = "other"
    
    @staticmethod
    def sanitize_request_data(data: Any, max_length: int = 1000) -> Optional[str]:
        """
        Sanitize request data for logging
        Removes sensitive information and limits size
        """
        if data is None:
            return None
        
        try:
            # Convert to dict if it's a Pydantic model
            if hasattr(data, "dict"):
                data_dict = data.dict()
            elif isinstance(data, dict):
                data_dict = data.copy()
            else:
                data_dict = {"data": str(data)}
            
            # Remove sensitive fields
            sensitive_fields = ["password", "token", "api_key", "secret", "authorization"]
            for field in sensitive_fields:
                if field in data_dict:
                    data_dict[field] = "***REDACTED***"
            
            # Limit size
            json_str = json.dumps(data_dict, ensure_ascii=False, default=str)
            if len(json_str) > max_length:
                json_str = json_str[:max_length] + "... (truncated)"
            
            return json_str
        except Exception as e:
            logger.warning(f"Failed to sanitize request data: {e}")
            return None
    
    @staticmethod
    def get_client_ip(request: Optional[Request]) -> Optional[str]:
        """Extract client IP address from request"""
        if request is None:
            return None
        
        try:
            # Check for forwarded IP (behind proxy/load balancer)
            forwarded_for = request.headers.get("X-Forwarded-For")
            if forwarded_for:
                # Take the first IP in the chain
                return forwarded_for.split(",")[0].strip()
            
            real_ip = request.headers.get("X-Real-IP")
            if real_ip:
                return real_ip
            
            if request.client:
                return request.client.host
            
            return None
        except Exception:
            return None
    
    @staticmethod
    def log_activity(
        db: Session,
        user: User,
        activity_type: str,
        endpoint: str,
        method: str,
        request: Optional[Request] = None,
        request_data: Optional[Any] = None,
        response_status: Optional[int] = None,
        duration_ms: Optional[float] = None
    ) -> ActivityLog:
        """
        Log a user activity
        
        Args:
            db: Database session
            user: User who performed the activity
            activity_type: Type of activity (use constants from ActivityLogger)
            endpoint: API endpoint path
            method: HTTP method
            request: FastAPI request object (optional, for IP and user agent)
            request_data: Request data to log (will be sanitized)
            response_status: HTTP response status code
            duration_ms: Request duration in milliseconds
        
        Returns:
            Created ActivityLog instance
        """
        try:
            # Sanitize request data
            sanitized_data = None
            if request_data is not None:
                sanitized_data = ActivityLogger.sanitize_request_data(request_data)
            
            # Get IP and user agent from request if available
            ip_address = None
            user_agent = None
            if request:
                ip_address = ActivityLogger.get_client_ip(request)
                user_agent = request.headers.get("User-Agent")
                # Limit user agent length
                if user_agent and len(user_agent) > 500:
                    user_agent = user_agent[:500]
            
            # Create activity log
            activity_log = ActivityLog(
                user_id=user.id,
                activity_type=activity_type,
                endpoint=endpoint,
                method=method,
                request_data=sanitized_data,
                response_status=response_status,
                ip_address=ip_address,
                user_agent=user_agent,
                duration_ms=duration_ms
            )
            
            db.add(activity_log)
            db.commit()
            db.refresh(activity_log)
            
            logger.info(
                f"Activity logged: {activity_type} by user {user.email}",
                user_id=user.id,
                activity_type=activity_type,
                endpoint=endpoint
            )
            
            return activity_log
        except Exception as e:
            logger.error(f"Failed to log activity: {e}", exc_info=e)
            db.rollback()
            # Don't raise exception - logging failure shouldn't break the request
            # Return a dummy object to avoid breaking callers
            return None
    
    @staticmethod
    def get_user_activities(
        db: Session,
        user_id: int,
        limit: int = 100,
        offset: int = 0,
        activity_type: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> tuple[list[ActivityLog], int]:
        """
        Get activity logs for a user
        
        Returns:
            Tuple of (activities list, total count)
        """
        query = db.query(ActivityLog).filter(ActivityLog.user_id == user_id)
        
        if activity_type:
            query = query.filter(ActivityLog.activity_type == activity_type)
        
        if start_date:
            query = query.filter(ActivityLog.created_at >= start_date)
        
        if end_date:
            query = query.filter(ActivityLog.created_at <= end_date)
        
        # Get total count
        total = query.count()
        
        # Get paginated results
        activities = query.order_by(ActivityLog.created_at.desc()).offset(offset).limit(limit).all()
        
        return activities, total
    
    @staticmethod
    def get_activity_stats(
        db: Session,
        user_id: int,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get activity statistics for a user
        
        Returns:
            Dictionary with activity statistics
        """
        from datetime import timedelta
        from sqlalchemy import func
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Total activities
        total = db.query(func.count(ActivityLog.id)).filter(
            ActivityLog.user_id == user_id,
            ActivityLog.created_at >= start_date
        ).scalar() or 0
        
        # Activities by type
        activities_by_type = db.query(
            ActivityLog.activity_type,
            func.count(ActivityLog.id).label("count")
        ).filter(
            ActivityLog.user_id == user_id,
            ActivityLog.created_at >= start_date
        ).group_by(ActivityLog.activity_type).all()
        
        # Activities by day - Use CAST for SQL Server compatibility
        activities_by_day = db.query(
            cast(ActivityLog.created_at, Date).label("date"),
            func.count(ActivityLog.id).label("count")
        ).filter(
            ActivityLog.user_id == user_id,
            ActivityLog.created_at >= start_date
        ).group_by(cast(ActivityLog.created_at, Date)).order_by("date").all()
        
        return {
            "total_activities": total,
            "period_days": days,
            "activities_by_type": {row[0]: row[1] for row in activities_by_type},
            "activities_by_day": [
                {"date": str(row[0]), "count": row[1]} 
                for row in activities_by_day
            ]
        }

