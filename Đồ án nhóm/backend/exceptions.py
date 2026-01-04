"""
Custom Exception Classes and Error Handling
Professional error handling with proper HTTP status codes and error messages
"""

from typing import Optional, Dict, Any
from fastapi import HTTPException, status


class BaseAPIException(HTTPException):
    """Base exception for API errors"""
    
    def __init__(
        self,
        status_code: int,
        detail: str,
        error_code: Optional[str] = None,
        error_type: Optional[str] = None,
        extra: Optional[Dict[str, Any]] = None
    ):
        self.error_code = error_code or f"ERR_{status_code}"
        self.error_type = error_type or self.__class__.__name__
        self.extra = extra or {}
        
        super().__init__(
            status_code=status_code,
            detail={
                "error": detail,
                "error_code": self.error_code,
                "error_type": self.error_type,
                **self.extra
            }
        )


class ValidationError(BaseAPIException):
    """Input validation error"""
    def __init__(self, detail: str, field: Optional[str] = None, **kwargs):
        extra = kwargs.pop("extra", {})
        if field:
            extra["field"] = field
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
            error_code="VALIDATION_ERROR",
            error_type="ValidationError",
            extra=extra,
            **kwargs
        )


class AuthenticationError(BaseAPIException):
    """Authentication failed"""
    def __init__(self, detail: str = "Authentication failed", **kwargs):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            error_code="AUTH_ERROR",
            error_type="AuthenticationError",
            **kwargs
        )


class AuthorizationError(BaseAPIException):
    """Authorization failed - insufficient permissions"""
    def __init__(self, detail: str = "Insufficient permissions", **kwargs):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            error_code="AUTHORIZATION_ERROR",
            error_type="AuthorizationError",
            **kwargs
        )


class NotFoundError(BaseAPIException):
    """Resource not found"""
    def __init__(self, resource: str = "Resource", **kwargs):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} not found",
            error_code="NOT_FOUND",
            error_type="NotFoundError",
            **kwargs
        )


class ConflictError(BaseAPIException):
    """Resource conflict (e.g., duplicate)"""
    def __init__(self, detail: str = "Resource conflict", **kwargs):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
            error_code="CONFLICT",
            error_type="ConflictError",
            **kwargs
        )


class RateLimitError(BaseAPIException):
    """Rate limit exceeded"""
    def __init__(self, detail: str = "Rate limit exceeded", retry_after: Optional[int] = None, **kwargs):
        extra = kwargs.pop("extra", {})
        if retry_after:
            extra["retry_after"] = retry_after
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail,
            error_code="RATE_LIMIT",
            error_type="RateLimitError",
            extra=extra,
            **kwargs
        )


class InternalServerError(BaseAPIException):
    """Internal server error"""
    def __init__(self, detail: str = "Internal server error", **kwargs):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code="INTERNAL_ERROR",
            error_type="InternalServerError",
            **kwargs
        )


class ServiceUnavailableError(BaseAPIException):
    """Service temporarily unavailable"""
    def __init__(self, detail: str = "Service temporarily unavailable", **kwargs):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail,
            error_code="SERVICE_UNAVAILABLE",
            error_type="ServiceUnavailableError",
            **kwargs
        )


class ExternalServiceError(BaseAPIException):
    """External service error (e.g., AI model, database)"""
    def __init__(self, service: str, detail: str = "External service error", **kwargs):
        extra = kwargs.pop("extra", {})
        extra["service"] = service
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail,
            error_code="EXTERNAL_SERVICE_ERROR",
            error_type="ExternalServiceError",
            extra=extra,
            **kwargs
        )


class ModelLoadError(ExternalServiceError):
    """AI model loading error"""
    def __init__(self, model_name: str, **kwargs):
        super().__init__(
            service="AI_MODEL",
            detail=f"Failed to load model: {model_name}",
            error_code="MODEL_LOAD_ERROR",
            error_type="ModelLoadError",
            extra={"model_name": model_name},
            **kwargs
        )


class DatabaseError(ExternalServiceError):
    """Database operation error"""
    def __init__(self, operation: str, **kwargs):
        super().__init__(
            service="DATABASE",
            detail=f"Database operation failed: {operation}",
            error_code="DATABASE_ERROR",
            error_type="DatabaseError",
            extra={"operation": operation},
            **kwargs
        )


class CrawlerError(ExternalServiceError):
    """Crawler error"""
    def __init__(self, platform: str, detail: str = "Crawler error", **kwargs):
        super().__init__(
            service="CRAWLER",
            detail=detail,
            error_code="CRAWLER_ERROR",
            error_type="CrawlerError",
            extra={"platform": platform},
            **kwargs
        )

