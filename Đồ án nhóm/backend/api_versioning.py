"""
API Versioning Support
Handles API versioning and backward compatibility
"""

from typing import Optional
from fastapi import APIRouter, Request
from fastapi.routing import APIRoute
from starlette.routing import Route

# Current API version
CURRENT_API_VERSION = "v1"
SUPPORTED_VERSIONS = ["v1"]


class VersionedAPIRouter(APIRouter):
    """API Router with versioning support"""
    
    def __init__(self, version: str = CURRENT_API_VERSION, *args, **kwargs):
        prefix = kwargs.get("prefix", "")
        if prefix and not prefix.startswith(f"/{version}"):
            kwargs["prefix"] = f"/{version}{prefix}"
        elif not prefix:
            kwargs["prefix"] = f"/{version}"
        
        super().__init__(*args, **kwargs)


def get_api_version(request: Request) -> str:
    """Extract API version from request"""
    # Check header first
    version = request.headers.get("X-API-Version")
    if version:
        return version
    
    # Check path
    path = request.url.path
    for v in SUPPORTED_VERSIONS:
        if f"/{v}/" in path:
            return v
    
    # Default to current version
    return CURRENT_API_VERSION


def validate_api_version(version: Optional[str] = None) -> str:
    """Validate and return API version"""
    if version is None:
        return CURRENT_API_VERSION
    
    if version not in SUPPORTED_VERSIONS:
        raise ValueError(f"Unsupported API version: {version}. Supported: {SUPPORTED_VERSIONS}")
    
    return version

