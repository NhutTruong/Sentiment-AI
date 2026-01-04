"""
Centralized Error Handling Middleware
Handles all exceptions and returns consistent error responses
"""

import traceback
from typing import Callable
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.exceptions import BaseAPIException
from backend.logging_config import get_logger

logger = get_logger(__name__)


async def exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Global exception handler for unhandled exceptions
    
    Args:
        request: FastAPI request object
        exc: Exception that was raised
    
    Returns:
        JSONResponse with error details
    """
    correlation_id = request.state.correlation_id if hasattr(request.state, "correlation_id") else "N/A"
    
    # Log the exception with full traceback
    try:
        logger.error(
            f"Unhandled exception: {type(exc).__name__}",
            exc_info=exc,
            correlation_id=correlation_id,
            path=request.url.path,
            method=request.method
        )
    except UnicodeEncodeError:
        # Fallback logging if encoding fails
        logger.error(
            f"Unhandled exception: {type(exc).__name__}",
            exc_info=exc,
            correlation_id=str(correlation_id),
            path=str(request.url.path),
            method=str(request.method)
        )
    
    # Return generic error (don't expose internal details in production)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "error_code": "INTERNAL_ERROR",
            "error_type": "InternalServerError",
            "correlation_id": correlation_id,
            "path": request.url.path
        }
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """
    Handler for HTTP exceptions
    
    Args:
        request: FastAPI request object
        exc: HTTPException that was raised
    
    Returns:
        JSONResponse with error details
    """
    correlation_id = request.state.correlation_id if hasattr(request.state, "correlation_id") else "N/A"
    
    logger.warning(
        f"HTTP exception: {exc.status_code} - {exc.detail}",
        correlation_id=correlation_id,
        path=request.url.path,
        status_code=exc.status_code
    )
    
    detail = exc.detail
    if isinstance(detail, dict):
        error_data = detail
    else:
        error_data = {
            "error": str(detail),
            "error_code": f"HTTP_{exc.status_code}",
            "error_type": "HTTPException"
        }
    
    error_data["correlation_id"] = correlation_id
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_data
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Handler for request validation errors
    
    Args:
        request: FastAPI request object
        exc: RequestValidationError that was raised
    
    Returns:
        JSONResponse with validation error details
    """
    correlation_id = request.state.correlation_id if hasattr(request.state, "correlation_id") else "N/A"
    
    errors = exc.errors()
    
    # Format error messages in Vietnamese for better UX
    formatted_errors = []
    for error in errors:
        field = ".".join(str(loc) for loc in error.get("loc", []))
        msg = error.get("msg", "Validation error")
        error_type = error.get("type", "")
        
        # Translate common validation errors to Vietnamese
        if "value_error" in error_type or "type_error" in error_type:
            if "email" in field.lower():
                msg = "Email không hợp lệ"
            elif "password" in field.lower():
                if "at least" in msg.lower() or "minimum" in msg.lower():
                    msg = "Mật khẩu phải có ít nhất 6 ký tự"
                else:
                    msg = "Mật khẩu không hợp lệ"
            else:
                msg = f"Giá trị không hợp lệ cho trường {field}"
        
        formatted_errors.append({
            "field": field,
            "message": msg,
            "type": error_type
        })
    
    logger.warning(
        f"Validation error: {len(errors)} errors",
        correlation_id=correlation_id,
        path=request.url.path,
        errors=errors
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Dữ liệu không hợp lệ",
            "error_code": "VALIDATION_ERROR",
            "error_type": "ValidationError",
            "correlation_id": correlation_id,
            "details": formatted_errors
        }
    )


async def api_exception_handler(request: Request, exc: BaseAPIException) -> JSONResponse:
    """
    Handler for custom API exceptions
    
    Args:
        request: FastAPI request object
        exc: BaseAPIException that was raised
    
    Returns:
        JSONResponse with error details
    """
    correlation_id = request.state.correlation_id if hasattr(request.state, "correlation_id") else "N/A"
    
    # Add correlation ID to error detail
    error_detail = exc.detail.copy() if isinstance(exc.detail, dict) else {"error": str(exc.detail)}
    error_detail["correlation_id"] = correlation_id
    
    # Log based on status code
    if exc.status_code >= 500:
        logger.error(
            f"API exception: {exc.error_type} - {error_detail.get('error', 'Unknown error')}",
            correlation_id=correlation_id,
            path=request.url.path,
            error_code=exc.error_code
        )
    else:
        logger.warning(
            f"API exception: {exc.error_type} - {error_detail.get('error', 'Unknown error')}",
            correlation_id=correlation_id,
            path=request.url.path,
            error_code=exc.error_code
        )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_detail
    )


def register_error_handlers(app) -> None:
    """
    Register all error handlers with FastAPI app
    
    Args:
        app: FastAPI application instance
    """
    app.add_exception_handler(Exception, exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(BaseAPIException, api_exception_handler)

