"""
Professional Logging Configuration
- Structured logging with JSON format for production
- Correlation IDs for request tracking
- Log levels and filtering
- Integration with monitoring systems
"""

import logging
import logging.handlers
import sys
import json
from datetime import datetime
from typing import Any, Dict, Optional
from contextvars import ContextVar
from pathlib import Path
import uuid

# Context variable for correlation ID
correlation_id: ContextVar[Optional[str]] = ContextVar('correlation_id', default=None)

class CorrelationIDFilter(logging.Filter):
    """Add correlation ID to log records"""
    def filter(self, record: logging.LogRecord) -> bool:
        record.correlation_id = correlation_id.get() or "N/A"
        return True

class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging"""
    def format(self, record: logging.LogRecord) -> str:
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "correlation_id": getattr(record, "correlation_id", "N/A"),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields
        if hasattr(record, "extra_fields"):
            log_data.update(record.extra_fields)
        
        try:
            return json.dumps(log_data, ensure_ascii=False)
        except UnicodeEncodeError:
            # Fallback: encode non-ASCII characters
            return json.dumps(log_data, ensure_ascii=True)

class StructuredLogger:
    """Wrapper for structured logging"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
    
    def _log_with_context(
        self, 
        level: int, 
        message: str, 
        extra_fields: Optional[Dict[str, Any]] = None,
        exc_info: Optional[Exception] = None
    ):
        """Log with additional context"""
        extra = {}
        if extra_fields:
            extra["extra_fields"] = extra_fields
        
        # Handle exc_info: if True, use sys.exc_info(); if Exception, use it
        if exc_info is True:
            exc_info = sys.exc_info()
        elif exc_info is False:
            exc_info = None
        
        self.logger.log(
            level, 
            message, 
            extra=extra,
            exc_info=exc_info
        )
    
    def debug(self, message: str, **kwargs):
        self._log_with_context(logging.DEBUG, message, kwargs)
    
    def info(self, message: str, **kwargs):
        self._log_with_context(logging.INFO, message, kwargs)
    
    def warning(self, message: str, **kwargs):
        self._log_with_context(logging.WARNING, message, kwargs)
    
    def error(self, message: str, exc_info: Optional[Exception] = None, **kwargs):
        self._log_with_context(logging.ERROR, message, kwargs, exc_info)
    
    def exception(self, message: str, **kwargs):
        """Log exception with exception info from current context"""
        self._log_with_context(logging.ERROR, message, kwargs, exc_info=True)
    
    def critical(self, message: str, exc_info: Optional[Exception] = None, **kwargs):
        self._log_with_context(logging.CRITICAL, message, kwargs, exc_info)

def setup_logging(
    log_level: str = "INFO",
    use_json: bool = False,
    log_file: Optional[str] = None
) -> None:
    """
    Setup professional logging configuration
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        use_json: Use JSON format for structured logging (production)
        log_file: Optional file path for file logging
    """
    level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Clear existing handlers
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.setLevel(level)
    
    # Create formatter
    if use_json:
        formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] [%(correlation_id)s] %(name)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    # Console handler with UTF-8 encoding support
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(CorrelationIDFilter())
    # Set encoding for Windows console (Python 3.7+)
    if hasattr(console_handler.stream, 'reconfigure'):
        try:
            console_handler.stream.reconfigure(encoding='utf-8', errors='replace')
        except (AttributeError, ValueError, OSError):
            pass  # If reconfigure fails, continue with default
    # For Windows, also try to set console code page to UTF-8
    try:
        if sys.platform == 'win32':
            import os
            # Try to set console to UTF-8 mode
            os.system('chcp 65001 >nul 2>&1')
    except Exception:
        pass  # Ignore if fails
    root_logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        # Create directory if it doesn't exist
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding='utf-8'  # Use UTF-8 encoding for file
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        file_handler.addFilter(CorrelationIDFilter())
        root_logger.addHandler(file_handler)
    
    # Set levels for third-party libraries
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("transformers").setLevel(logging.WARNING)

def get_logger(name: str) -> StructuredLogger:
    """Get a structured logger instance"""
    return StructuredLogger(name)

def set_correlation_id(cid: Optional[str] = None) -> str:
    """Set correlation ID for current context"""
    if cid is None:
        cid = str(uuid.uuid4())
    correlation_id.set(cid)
    return cid

def get_correlation_id() -> Optional[str]:
    """Get current correlation ID"""
    return correlation_id.get()

