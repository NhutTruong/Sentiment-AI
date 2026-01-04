"""
Activity Logging Middleware
Automatically logs user activities for authenticated requests
"""

import time
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session

from backend.db import SessionLocal
from backend.activity_logging import ActivityLogger
from backend.auth import get_current_user_optional
from backend.logging_config import get_logger

logger = get_logger(__name__)


# Endpoints to exclude from activity logging
EXCLUDED_PATHS = {
    "/health",
    "/metrics",
    "/docs",
    "/redoc",
    "/openapi.json",
    "/auth/token",  # Login endpoint - will be logged separately
    "/auth/register",  # Register endpoint - will be logged separately
    "/auth/me",  # Just checking login status
}


def should_log_activity(path: str) -> bool:
    """Check if an endpoint should be logged"""
    # Don't log excluded paths
    for excluded in EXCLUDED_PATHS:
        if path.startswith(excluded):
            return False
    return True


def get_activity_type_from_path(path: str, method: str) -> str:
    """Determine activity type from endpoint path"""
    path_lower = path.lower()
    
    if "/sentiment" in path_lower:
        return ActivityLogger.ACTIVITY_SENTIMENT
    elif "/shopee" in path_lower or "/product" in path_lower:
        if "/batch" in path_lower:
            return ActivityLogger.ACTIVITY_BATCH_ANALYSIS
        elif "/compare" in path_lower:
            return ActivityLogger.ACTIVITY_COMPARISON
        else:
            return ActivityLogger.ACTIVITY_PRODUCT_ANALYSIS
    elif "/export" in path_lower:
        return ActivityLogger.ACTIVITY_EXPORT
    elif "/rag/chat" in path_lower or "/chatbot" in path_lower:
        return ActivityLogger.ACTIVITY_CHATBOT
    elif "/crawl" in path_lower:
        return ActivityLogger.ACTIVITY_CRAWL
    elif "/dashboard" in path_lower:
        return ActivityLogger.ACTIVITY_VIEW_DASHBOARD
    elif "/report" in path_lower:
        return ActivityLogger.ACTIVITY_VIEW_REPORT
    else:
        return ActivityLogger.ACTIVITY_OTHER


class ActivityLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to automatically log user activities"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Skip if should not log
        if not should_log_activity(request.url.path):
            return await call_next(request)
        
        # Get user if authenticated
        user = None
        try:
            # Create a database session for this request
            db = SessionLocal()
            try:
                # Try to get current user (optional - won't raise if not authenticated)
                from backend.auth import get_current_user_optional
                # Extract token from header
                authorization = request.headers.get("Authorization")
                if authorization:
                    try:
                        scheme, token = authorization.split()
                        if scheme.lower() == "bearer":
                            # Decode token to get user
                            from backend.auth import SECRET_KEY, ALGORITHM
                            from jose import jwt
                            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
                            email = payload.get("sub")
                            if email:
                                from backend.models import User
                                user = db.query(User).filter(User.email == email).first()
                    except Exception:
                        pass  # Invalid token, user stays None
            finally:
                db.close()
        except Exception as e:
            logger.warning(f"Failed to get user for activity logging: {e}")
        
        # Only log if user is authenticated
        if user is None:
            return await call_next(request)
        
        # Track request start time
        start_time = time.time()
        
        # Process request
        try:
            response = await call_next(request)
            duration_ms = (time.time() - start_time) * 1000
            status_code = response.status_code
            
            # Log activity in background (don't block response)
            try:
                db = SessionLocal()
                try:
                    ActivityLogger.log_activity(
                        db=db,
                        user=user,
                        activity_type=get_activity_type_from_path(request.url.path, request.method),
                        endpoint=request.url.path,
                        method=request.method,
                        request=request,
                        response_status=status_code,
                        duration_ms=duration_ms
                    )
                finally:
                    db.close()
            except Exception as e:
                logger.warning(f"Failed to log activity: {e}")
            
            return response
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            status_code = 500
            
            # Log failed request
            try:
                db = SessionLocal()
                try:
                    ActivityLogger.log_activity(
                        db=db,
                        user=user,
                        activity_type=get_activity_type_from_path(request.url.path, request.method),
                        endpoint=request.url.path,
                        method=request.method,
                        request=request,
                        response_status=status_code,
                        duration_ms=duration_ms
                    )
                finally:
                    db.close()
            except Exception:
                pass
            
            raise

