from pydantic import BaseModel, EmailStr, field_validator, field_serializer
from typing import Optional, Any
from datetime import datetime


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password length"""
        if not isinstance(v, str):
            raise ValueError("Password must be a string")
        
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters long")
        
        # Note: We don't validate byte length here because:
        # 1. get_password_hash() will automatically truncate to 72 bytes
        # 2. Validation here can cause false positives with certain encodings
        # 3. Truncation is safe and transparent to the user
        
        return v


class UserOut(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    is_admin: Optional[bool] = False
    created_at: Optional[str] = None
    # Profile fields
    full_name: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    email_verified: Optional[bool] = False
    last_login: Optional[str] = None

    class Config:
        from_attributes = True
    
    @classmethod
    def from_orm(cls, obj):
        """Custom from_orm to convert datetime to string"""
        data = {
            "id": obj.id,
            "email": obj.email,
            "is_active": obj.is_active,
            "is_admin": getattr(obj, "is_admin", False),
            "created_at": obj.created_at.isoformat() if obj.created_at else None,
            "full_name": getattr(obj, "full_name", None),
            "phone": getattr(obj, "phone", None),
            "avatar_url": getattr(obj, "avatar_url", None),
            "email_verified": getattr(obj, "email_verified", False),
            "last_login": obj.last_login.isoformat() if hasattr(obj, "last_login") and obj.last_login else None
        }
        return cls(**data)


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None


class PasswordChange(BaseModel):
    current_password: str
    new_password: str
    
    @field_validator('new_password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password length"""
        if not isinstance(v, str):
            raise ValueError("Password must be a string")
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters long")
        return v


class ComplaintCreate(BaseModel):
    text: str
    user_id: Optional[int] = None


class ComplaintOut(BaseModel):
    id: int
    text: str
    processed_text: Optional[str]
    created_at: Optional[str]

    class Config:
        from_attributes = True


class AnalysisOut(BaseModel):
    id: int
    complaint_id: int
    sentiment_label: Optional[str]
    sentiment_score: Optional[float]
    summary: Optional[str]
    keywords: Optional[str]
    urgency_score: Optional[float]
    urgency_routing: Optional[str]
    created_at: Optional[str]

    class Config:
        from_attributes = True


class ActivityLogOut(BaseModel):
    id: int
    user_id: int
    activity_type: str
    endpoint: str
    method: str
    request_data: Optional[str]
    response_status: Optional[int]
    ip_address: Optional[str]
    user_agent: Optional[str]
    duration_ms: Optional[float]
    created_at: str

    class Config:
        from_attributes = True


class ActivityStatsOut(BaseModel):
    total_activities: int
    period_days: int
    activities_by_type: dict[str, int]
    activities_by_day: list[dict[str, Any]]

    class Config:
        from_attributes = True


class SentimentHistoryOut(BaseModel):
    id: int
    user_id: int
    text: str
    text_preview: Optional[str]
    label: Optional[str]
    score: Optional[float]
    verdict: Optional[str]
    engine: Optional[str]
    sentiment_category: Optional[str]
    confidence_level: Optional[str]
    is_positive: Optional[bool]
    result_data: Optional[str]
    created_at: str

    class Config:
        from_attributes = True