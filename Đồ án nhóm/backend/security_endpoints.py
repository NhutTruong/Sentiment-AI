"""
Security Endpoints - Session management, API keys, 2FA, Security audit
"""

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta, timezone
import secrets
import hashlib
from jose import jwt

from backend.db import get_db
from backend.models import UserSession, ApiKey, SecurityEvent, User
from backend.auth import get_current_user, get_password_hash, verify_password, SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

router = APIRouter(prefix="/security", tags=["security"])


class SessionOut(BaseModel):
    id: int
    ip_address: Optional[str]
    user_agent: Optional[str]
    last_activity: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ApiKeyOut(BaseModel):
    id: int
    name: str
    key_prefix: str
    last_used: Optional[datetime]
    expires_at: Optional[datetime]
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True


class ApiKeyCreate(BaseModel):
    name: str
    expires_days: Optional[int] = None  # None = never expires


class ApiKeyResponse(BaseModel):
    id: int
    name: str
    key: str  # Only shown once
    key_prefix: str
    expires_at: Optional[datetime]
    created_at: datetime
    message: str


class SecurityEventOut(BaseModel):
    id: int
    event_type: str
    ip_address: Optional[str]
    user_agent: Optional[str]
    details: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


def log_security_event(
    db: Session,
    user_id: Optional[int],
    event_type: str,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    details: Optional[dict] = None
):
    """Helper to log security events"""
    event = SecurityEvent(
        user_id=user_id,
        event_type=event_type,
        ip_address=ip_address,
        user_agent=user_agent,
        details=str(details) if details else None
    )
    db.add(event)
    db.commit()


@router.get("/sessions", response_model=List[SessionOut])
def get_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all active sessions for current user"""
    sessions = db.query(UserSession).filter(
        UserSession.user_id == current_user.id,
        UserSession.expires_at > datetime.now(timezone.utc)
    ).order_by(UserSession.last_activity.desc()).all()
    
    return sessions


@router.delete("/sessions/{session_id}", response_model=dict)
def revoke_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Revoke a specific session"""
    session = db.query(UserSession).filter(
        UserSession.id == session_id,
        UserSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    db.delete(session)
    db.commit()
    
    log_security_event(
        db, current_user.id, "session_revoked",
        details={"session_id": session_id}
    )
    
    return {"message": "Session revoked"}


@router.delete("/sessions/all", response_model=dict)
def revoke_all_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Revoke all sessions except current one"""
    # Get current token from request (would need to extract from header)
    # For now, revoke all
    deleted = db.query(UserSession).filter(
        UserSession.user_id == current_user.id
    ).delete()
    db.commit()
    
    log_security_event(db, current_user.id, "all_sessions_revoked")
    
    return {"message": f"{deleted} sessions revoked"}


@router.get("/api-keys", response_model=List[ApiKeyOut])
def get_api_keys(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all API keys for current user"""
    keys = db.query(ApiKey).filter(
        ApiKey.user_id == current_user.id
    ).order_by(ApiKey.created_at.desc()).all()
    
    return keys


@router.post("/api-keys", response_model=ApiKeyResponse)
def create_api_key(
    key_data: ApiKeyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new API key"""
    # Generate secure random key
    raw_key = secrets.token_urlsafe(32)
    key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
    key_prefix = raw_key[:8] + "..."
    
    expires_at = None
    if key_data.expires_days:
        expires_at = datetime.now(timezone.utc) + timedelta(days=key_data.expires_days)
    
    api_key = ApiKey(
        user_id=current_user.id,
        name=key_data.name,
        key_hash=key_hash,
        key_prefix=key_prefix,
        expires_at=expires_at
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    
    log_security_event(
        db, current_user.id, "api_key_created",
        details={"key_name": key_data.name}
    )
    
    return ApiKeyResponse(
        id=api_key.id,
        name=api_key.name,
        key=raw_key,  # Only shown once
        key_prefix=api_key.key_prefix,
        expires_at=api_key.expires_at,
        created_at=api_key.created_at,
        message="Save this key securely. It will not be shown again."
    )


@router.delete("/api-keys/{key_id}", response_model=dict)
def revoke_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Revoke an API key"""
    api_key = db.query(ApiKey).filter(
        ApiKey.id == key_id,
        ApiKey.user_id == current_user.id
    ).first()
    
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")
    
    api_key.is_active = False
    db.commit()
    
    log_security_event(
        db, current_user.id, "api_key_revoked",
        details={"key_id": key_id, "key_name": api_key.name}
    )
    
    return {"message": "API key revoked"}


@router.get("/events", response_model=List[SecurityEventOut])
def get_security_events(
    skip: int = 0,
    limit: int = 50,
    event_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get security events for current user"""
    query = db.query(SecurityEvent).filter(
        SecurityEvent.user_id == current_user.id
    )
    
    if event_type:
        query = query.filter(SecurityEvent.event_type == event_type)
    
    events = query.order_by(SecurityEvent.created_at.desc()).offset(skip).limit(limit).all()
    return events

