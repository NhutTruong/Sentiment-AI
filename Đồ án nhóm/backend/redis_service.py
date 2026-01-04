"""
Redis Service - Centralized Redis connection management
Provides Redis client and RQ Queue instances for the application
"""

import os
import logging
from typing import Optional
from redis import Redis
from rq import Queue

# Import config for Redis URL
try:
    from backend.config import REDIS_URL
except ImportError:
    REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

logger = logging.getLogger(__name__)

# Global Redis client and Queue instances
_redis_client: Optional[Redis] = None
_rq_queue: Optional[Queue] = None
_redis_available: bool = False


def init_redis() -> bool:
    """
    Initialize Redis connection at application startup.
    Returns True if Redis is successfully connected, False otherwise.
    """
    global _redis_client, _rq_queue, _redis_available
    
    try:
        # Get Redis URL from config or environment
        redis_url = REDIS_URL
        
        # Create Redis client
        _redis_client = Redis.from_url(redis_url, decode_responses=False)
        
        # Test connection
        _redis_client.ping()
        
        # Create RQ Queue
        _rq_queue = Queue(connection=_redis_client)
        
        _redis_available = True
        logger.info(f"✓ Redis connected successfully: {redis_url}")
        return True
        
    except ImportError:
        logger.warning("Redis library not installed. Install with: pip install redis rq")
        _redis_available = False
        return False
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}. Redis features will be disabled.")
        _redis_available = False
        _redis_client = None
        _rq_queue = None
        return False


def get_redis_client() -> Optional[Redis]:
    """
    Get the global Redis client instance.
    Returns None if Redis is not available.
    """
    global _redis_client, _redis_available
    
    if not _redis_available or _redis_client is None:
        # Try to initialize if not already done
        if _redis_client is None:
            init_redis()
    
    return _redis_client


def get_rq_queue() -> Optional[Queue]:
    """
    Get the global RQ Queue instance.
    Returns None if Redis is not available.
    """
    global _rq_queue, _redis_available
    
    if not _redis_available or _rq_queue is None:
        # Try to initialize if not already done
        if _redis_client is None:
            init_redis()
    
    return _rq_queue


def is_redis_available() -> bool:
    """Check if Redis is available and connected"""
    global _redis_available
    
    if not _redis_available:
        return False
    
    # Test connection
    try:
        client = get_redis_client()
        if client:
            client.ping()
            return True
    except Exception:
        _redis_available = False
        return False
    
    return False


def close_redis():
    """Close Redis connection (for cleanup)"""
    global _redis_client, _rq_queue, _redis_available
    
    try:
        if _redis_client:
            _redis_client.close()
    except Exception:
        pass
    
    _redis_client = None
    _rq_queue = None
    _redis_available = False

