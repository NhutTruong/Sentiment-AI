"""
Rate Limiting - Centralized rate limiter to avoid circular imports
This module exports rate_limiter that can be imported by other modules
"""

from fastapi import HTTPException, Request, Depends
from typing import Optional
import time
import os
from collections import defaultdict

# Import config for rate limit settings
try:
    from backend.config import RATE_LIMIT_PER_MIN, RATE_LIMIT_BURST
    from backend.auth import get_api_key
except ImportError:
    RATE_LIMIT_PER_MIN = 60
    RATE_LIMIT_BURST = 120
    get_api_key = None

# Rate limiter buckets (in-memory fallback)
_rate_buckets = {}


def _get_redis():
    """Get Redis client if available - uses centralized redis_service"""
    try:
        from backend.redis_service import get_redis_client, is_redis_available
        if is_redis_available():
            return get_redis_client()
        return None
    except Exception:
        return None


async def rate_limiter(request: Request, api_key: Optional[str] = None):
    """
    Rate limiter dependency - supports Redis or in-memory fallback
    This is the same implementation as in app_api.py to avoid circular imports
    """
    key = api_key or (request.client.host if request.client else "anonymous")
    rclient = _get_redis()
    now = time.time()
    
    # If Redis configured, use Redis-based rate limiting
    if rclient:
        try:
            bucket_key = f"rl:{key}"
            window = 60
            max_tokens = int(RATE_LIMIT_BURST)
            ts = int(now // window)
            redis_field = f"{bucket_key}:{ts}"
            count = rclient.incr(redis_field)
            if count == 1:
                rclient.expire(redis_field, window + 5)
            if count > max_tokens:
                raise HTTPException(status_code=429, detail="Rate limit exceeded")
            return
        except HTTPException:
            raise
        except Exception:
            # fallback to in-memory if Redis fails
            pass
    
    # Fallback in-memory token bucket
    bucket = _rate_buckets.get(key)
    if bucket is None:
        bucket = {"tokens": RATE_LIMIT_BURST, "last": now}
        _rate_buckets[key] = bucket
    
    # Refill tokens
    refill_per_sec = RATE_LIMIT_PER_MIN / 60.0
    elapsed = now - bucket["last"]
    bucket["tokens"] = min(RATE_LIMIT_BURST, bucket["tokens"] + refill_per_sec * elapsed)
    bucket["last"] = now
    
    # Check if we have tokens
    if bucket["tokens"] < 1:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    
    # Consume a token
    bucket["tokens"] -= 1
    return

