"""
Health Check Endpoints
Provides health, readiness, and liveness probes for Kubernetes and monitoring
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import text
import time
import psutil
import os

from backend.db import get_db, engine
from backend.logging_config import get_logger
from backend.exceptions import ServiceUnavailableError

logger = get_logger(__name__)

router = APIRouter(prefix="/health", tags=["Health"])


class HealthChecker:
    """Health check service"""
    
    def __init__(self):
        self.start_time = time.time()
        self.checks: Dict[str, bool] = {}
        self.check_times: Dict[str, float] = {}
    
    def check_database(self, db: Session) -> tuple[bool, Optional[str]]:  # type: ignore
        """Check database connectivity"""
        try:
            start = time.time()
            db.execute(text("SELECT 1"))
            elapsed = time.time() - start
            self.check_times["database"] = elapsed
            return True, None
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False, str(e)
    
    def check_redis(self) -> tuple[bool, Optional[str]]:  # type: ignore
        """Check Redis connectivity (if configured)"""
        try:
            from backend.cache_service import CacheService
            cache = CacheService()
            start = time.time()
            cache.set("health_check", "ok", ttl=1)
            result = cache.get("health_check")
            elapsed = time.time() - start
            self.check_times["redis"] = elapsed
            
            if result == "ok":
                return True, None
            return False, "Redis check failed"
        except Exception as e:
            logger.warning(f"Redis not available: {e}")
            return None, None  # Redis is optional
    
    def check_disk_space(self, threshold_percent: float = 90.0) -> tuple[bool, Optional[str]]:  # type: ignore
        """Check disk space availability"""
        try:
            disk = psutil.disk_usage('/')
            used_percent = (disk.used / disk.total) * 100
            
            if used_percent >= threshold_percent:
                return False, f"Disk usage at {used_percent:.1f}%"
            return True, None
        except Exception as e:
            logger.warning(f"Could not check disk space: {e}")
            return True, None  # Don't fail if we can't check
    
    def check_memory(self, threshold_percent: float = 95.0) -> tuple[bool, Optional[str]]:  # type: ignore
        """Check memory availability"""
        try:
            memory = psutil.virtual_memory()
            if memory.percent >= threshold_percent:
                return False, f"Memory usage at {memory.percent:.1f}%"
            return True, None
        except Exception as e:
            logger.warning(f"Could not check memory: {e}")
            return True, None
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get system information"""
        try:
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            cpu_percent = psutil.cpu_percent(interval=0.1)
            
            return {
                "cpu_percent": cpu_percent,
                "memory": {
                    "total_gb": round(memory.total / (1024**3), 2),
                    "available_gb": round(memory.available / (1024**3), 2),
                    "used_percent": memory.percent
                },
                "disk": {
                    "total_gb": round(disk.total / (1024**3), 2),
                    "free_gb": round(disk.free / (1024**3), 2),
                    "used_percent": round((disk.used / disk.total) * 100, 2)
                },
                "uptime_seconds": round(time.time() - self.start_time, 2)
            }
        except Exception as e:
            logger.warning(f"Could not get system info: {e}")
            return {}


health_checker = HealthChecker()


@router.get("/")
async def health_check() -> Dict[str, Any]:
    """
    Basic health check endpoint
    Returns 200 if service is running
    """
    return {
        "status": "healthy",
        "service": "sentiview-ai",
        "uptime_seconds": round(time.time() - health_checker.start_time, 2)
    }


@router.get("/live")
async def liveness_probe() -> Dict[str, str]:
    """
    Liveness probe for Kubernetes
    Returns 200 if the application is alive
    """
    return {"status": "alive"}


@router.get("/ready")
async def readiness_probe(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Readiness probe for Kubernetes
    Checks if the service is ready to accept traffic
    """
    checks = {
        "database": health_checker.check_database(db),
    }
    
    # Optional checks
    redis_check = health_checker.check_redis()
    if redis_check[0] is not None:
        checks["redis"] = redis_check
    
    # System checks
    checks["disk"] = health_checker.check_disk_space()
    checks["memory"] = health_checker.check_memory()
    
    # Determine overall status
    all_healthy = all(
        result[0] is True or result[0] is None  # None means optional and not available
        for result in checks.values()
    )
    
    if not all_healthy:
        failed_checks = {
            name: result[1] 
            for name, result in checks.items() 
            if result[0] is False
        }
        logger.warning(f"Readiness check failed: {failed_checks}")
        raise ServiceUnavailableError(
            detail="Service not ready",
            extra={"failed_checks": failed_checks}
        )
    
    return {
        "status": "ready",
        "checks": {
            name: {
                "status": "ok" if result[0] else ("unavailable" if result[0] is None else "failed"),
                "message": result[1]
            }
            for name, result in checks.items()
        },
        "check_times": health_checker.check_times
    }


@router.get("/detailed")
async def detailed_health_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Detailed health check with system information
    Useful for monitoring and debugging
    """
    checks = {
        "database": health_checker.check_database(db),
    }
    
    redis_check = health_checker.check_redis()
    if redis_check[0] is not None:
        checks["redis"] = redis_check
    
    checks["disk"] = health_checker.check_disk_space()
    checks["memory"] = health_checker.check_memory()
    
    system_info = health_checker.get_system_info()
    
    all_healthy = all(
        result[0] is True or result[0] is None
        for result in checks.values()
    )
    
    return {
        "status": "healthy" if all_healthy else "degraded",
        "service": "sentiview-ai",
        "version": os.environ.get("APP_VERSION", "1.0.0"),
        "uptime_seconds": round(time.time() - health_checker.start_time, 2),
        "checks": {
            name: {
                "status": "ok" if result[0] else ("unavailable" if result[0] is None else "failed"),
                "message": result[1],
                "response_time_ms": round(health_checker.check_times.get(name, 0) * 1000, 2)
            }
            for name, result in checks.items()
        },
        "system": system_info
    }

