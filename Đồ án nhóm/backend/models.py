from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float, Boolean, Unicode, UnicodeText
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import os

from .db import Base

# Helper to determine if we should use Unicode types (for SQL Server)
_use_unicode = os.environ.get("USE_SQL_SERVER", "true").lower() in ("true", "1", "yes")


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean(), default=True)
    is_admin = Column(Boolean(), default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Profile fields
    full_name = Column(Unicode(255) if _use_unicode else String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    email_verified = Column(Boolean(), default=False)
    verification_token = Column(String(100), nullable=True)
    last_login = Column(DateTime(timezone=True), nullable=True)
    password_changed_at = Column(DateTime(timezone=True), nullable=True)
    
    # OAuth2 fields
    oauth_provider = Column(String(50), nullable=True, index=True)  # google, github, facebook
    oauth_id = Column(String(255), nullable=True)  # Provider's user ID

    complaints = relationship("Complaint", back_populates="user")
    # activity_logs relationship is defined in ActivityLog model


class Complaint(Base):
    __tablename__ = "complaints"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    text = Column(Text, nullable=False)
    processed_text = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    analysis = relationship("AnalysisResult", back_populates="complaint", uselist=False)
    user = relationship("User", back_populates="complaints")


class AnalysisResult(Base):
    __tablename__ = "analysis_results"
    id = Column(Integer, primary_key=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False, index=True)
    sentiment_label = Column(String(128))
    sentiment_score = Column(Float)
    summary = Column(Text)
    keywords = Column(Text)  # comma-separated keywords or JSON
    urgency_score = Column(Float)
    urgency_routing = Column(String(64))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    complaint = relationship("Complaint", back_populates="analysis")


class ActivityLog(Base):
    """Activity log for tracking user actions when logged in"""
    __tablename__ = "activity_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    activity_type = Column(String(100), nullable=False, index=True)  # e.g., "sentiment_analysis", "product_analysis", "export", etc.
    endpoint = Column(String(255), nullable=False)  # API endpoint
    method = Column(String(10), nullable=False)  # HTTP method
    request_data = Column(Text, nullable=True)  # JSON string of request data (sanitized)
    response_status = Column(Integer, nullable=True)  # HTTP status code
    ip_address = Column(String(45), nullable=True)  # IPv4 or IPv6
    user_agent = Column(String(500), nullable=True)
    duration_ms = Column(Float, nullable=True)  # Request duration in milliseconds
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    user = relationship("User", backref="activity_logs")


class ShoppingArticle(Base):
    """Shopping support articles from trusted Vietnamese websites"""
    __tablename__ = "shopping_articles"
    
    id = Column(Integer, primary_key=True, index=True)
    _use_unicode = os.environ.get("USE_SQL_SERVER", "true").lower() in ("true", "1", "yes")
    title = Column(UnicodeText if _use_unicode else Text, nullable=False)
    summary = Column(UnicodeText if _use_unicode else Text, nullable=True)
    content = Column(UnicodeText if _use_unicode else Text, nullable=True)
    image_url = Column(String(500), nullable=True)
    source_url = Column(String(500), nullable=False, unique=True, index=True)
    source = Column(String(50), nullable=False, index=True)  # vnexpress, dantri, etc.
    category = Column(String(50), nullable=False, index=True)  # fashion, electronics, etc.
    published_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    view_count = Column(Integer, default=0)
    is_active = Column(Boolean(), default=True)


class ShoppingTip(Base):
    """Shopping tips - Short, actionable tips for users"""
    __tablename__ = "shopping_tips"
    
    id = Column(Integer, primary_key=True, index=True)
    _use_unicode = os.environ.get("USE_SQL_SERVER", "true").lower() in ("true", "1", "yes")
    title = Column(Unicode(255) if _use_unicode else String(255), nullable=False)
    content = Column(UnicodeText if _use_unicode else Text, nullable=False)
    category = Column(String(50), nullable=False, index=True)  # fashion, electronics, beauty, home, etc.
    icon = Column(String(100), nullable=True)  # Emoji or icon name
    priority = Column(Integer, default=0, index=True)  # For sorting, higher = more important
    view_count = Column(Integer, default=0)
    is_active = Column(Boolean(), default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)  # Admin who created this


class KnowledgeArticle(Base):
    """Knowledge articles - Longer articles, reviews, case-studies"""
    __tablename__ = "knowledge_articles"
    
    id = Column(Integer, primary_key=True, index=True)
    _use_unicode = os.environ.get("USE_SQL_SERVER", "true").lower() in ("true", "1", "yes")
    title = Column(UnicodeText if _use_unicode else Text, nullable=False)
    summary = Column(UnicodeText if _use_unicode else Text, nullable=True)
    content = Column(UnicodeText if _use_unicode else Text, nullable=False)
    category = Column(String(50), nullable=False, index=True)  # review, case-study, guide, etc.
    article_type = Column(String(50), nullable=False, default="guide")  # review, case-study, guide, tutorial
    image_url = Column(String(500), nullable=True)
    author = Column(Unicode(255) if _use_unicode else String(255), nullable=True)
    tags = Column(UnicodeText if _use_unicode else Text, nullable=True)  # JSON array or comma-separated
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    is_featured = Column(Boolean(), default=False, index=True)
    is_active = Column(Boolean(), default=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)  # Admin who created this


class SentimentHistory(Base):
    """History of sentiment analysis results for logged-in users"""
    __tablename__ = "sentiment_history"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    # Use Unicode/UnicodeText for SQL Server to properly store Vietnamese characters
    # For SQL Server, this maps to NVARCHAR/NTEXT
    # For other databases, this maps to VARCHAR/TEXT with UTF-8
    _use_unicode = os.environ.get("USE_SQL_SERVER", "true").lower() in ("true", "1", "yes")
    text = Column(UnicodeText if _use_unicode else Text, nullable=False)  # Original text analyzed
    text_preview = Column(Unicode(200) if _use_unicode else String(200), nullable=True)  # Preview for display
    label = Column(Unicode(50) if _use_unicode else String(50), nullable=True)  # POSITIVE, NEGATIVE, etc.
    score = Column(Float, nullable=True)  # Confidence score
    verdict = Column(Unicode(100) if _use_unicode else String(100), nullable=True)  # "Đánh giá tốt", "Đánh giá chưa tốt"
    engine = Column(String(50), nullable=True)  # phobert, bilstm, sklearn_clf
    sentiment_category = Column(Unicode(50) if _use_unicode else String(50), nullable=True)  # Tích cực, Tiêu cực
    confidence_level = Column(Unicode(50) if _use_unicode else String(50), nullable=True)  # Cao, Trung bình, Thấp
    is_positive = Column(Boolean(), nullable=True)
    result_data = Column(UnicodeText if _use_unicode else Text, nullable=True)  # JSON string of full result
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    user = relationship("User", backref="sentiment_history")


class Notification(Base):
    """Persistent notifications for users"""
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    type = Column(String(50), nullable=False)  # alert, info, success, warning, error
    title = Column(Unicode(255) if _use_unicode else String(255), nullable=False)
    message = Column(UnicodeText if _use_unicode else Text, nullable=False)
    read = Column(Boolean(), default=False, index=True)
    read_at = Column(DateTime(timezone=True), nullable=True)
    action_url = Column(String(500), nullable=True)  # Link to navigate
    metadata_json = Column(Text, nullable=True)  # JSON data (renamed from 'metadata' - reserved in SQLAlchemy)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    user = relationship("User", backref="notifications")


class NotificationPreference(Base):
    """User notification preferences"""
    __tablename__ = "notification_preferences"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False, index=True)
    email_enabled = Column(Boolean(), default=True)
    email_analysis_complete = Column(Boolean(), default=True)
    email_alerts = Column(Boolean(), default=True)
    email_reports = Column(Boolean(), default=False)
    push_enabled = Column(Boolean(), default=True)
    preferences = Column(Text, nullable=True)  # JSON
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    user = relationship("User", backref="notification_preference", uselist=False)


class UserSession(Base):
    """Active user sessions for security management"""
    __tablename__ = "user_sessions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    token = Column(String(500), nullable=False, unique=True, index=True)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    last_activity = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    user = relationship("User", backref="sessions")


class ApiKey(Base):
    """User API keys for programmatic access"""
    __tablename__ = "api_keys"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(Unicode(255) if _use_unicode else String(255), nullable=False)
    key_hash = Column(String(255), nullable=False, unique=True, index=True)
    key_prefix = Column(String(20), nullable=False)  # First few chars for display
    last_used = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    is_active = Column(Boolean(), default=True, index=True)
    
    user = relationship("User", backref="api_keys")


class SecurityEvent(Base):
    """Security audit log"""
    __tablename__ = "security_events"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    event_type = Column(String(50), nullable=False, index=True)  # login_failed, password_changed, 2fa_enabled, etc.
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    details = Column(Text, nullable=True)  # JSON
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    user = relationship("User", backref="security_events")


class ExportTemplate(Base):
    """Saved export templates for users"""
    __tablename__ = "export_templates"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(Unicode(255) if _use_unicode else String(255), nullable=False)
    format = Column(String(20), nullable=False)  # json, csv, excel, pdf
    fields = Column(Text, nullable=False)  # JSON array of fields
    filters = Column(Text, nullable=True)  # JSON filters
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    user = relationship("User", backref="export_templates")


class ScheduledExport(Base):
    """Scheduled exports for users"""
    __tablename__ = "scheduled_exports"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    template_id = Column(Integer, ForeignKey("export_templates.id"), nullable=True)
    schedule = Column(String(100), nullable=False)  # cron expression
    email_recipients = Column(Text, nullable=True)  # JSON array
    enabled = Column(Boolean(), default=True, index=True)
    last_run = Column(DateTime(timezone=True), nullable=True)
    next_run = Column(DateTime(timezone=True), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", backref="scheduled_exports")
    template = relationship("ExportTemplate")