"""
Gamification models for SQLAlchemy
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Float, Text, Unicode
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.db import Base

# Check if Unicode is available (SQL Server compatibility)
try:
    from sqlalchemy import Unicode
    _use_unicode = True
except ImportError:
    _use_unicode = False


class UserPoints(Base):
    """User points and statistics"""
    __tablename__ = 'user_points'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, unique=True, index=True)
    total_points = Column(Integer, default=0, nullable=False)
    current_login_streak = Column(Integer, default=0, nullable=False)
    longest_login_streak = Column(Integer, default=0, nullable=False)
    current_analysis_streak = Column(Integer, default=0, nullable=False)
    longest_analysis_streak = Column(Integer, default=0, nullable=False)
    total_analyses = Column(Integer, default=0, nullable=False)
    total_reviews_analyzed = Column(Integer, default=0, nullable=False)
    total_comparisons = Column(Integer, default=0, nullable=False)
    total_exports = Column(Integer, default=0, nullable=False)
    total_shares = Column(Integer, default=0, nullable=False)
    last_login_date = Column(DateTime(timezone=True), nullable=True)
    last_analysis_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    achievements = relationship('UserAchievement', back_populates='user_points', cascade='all, delete-orphan')


class Achievement(Base):
    """Achievement definitions"""
    __tablename__ = 'achievements'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(Unicode(200) if _use_unicode else String(200), nullable=False)
    description = Column(Unicode(500) if _use_unicode else String(500), nullable=False)
    icon = Column(Unicode(50) if _use_unicode else String(50), nullable=False, default='🏆')
    rarity = Column(String(20), nullable=False, default='common')  # common, rare, epic, legendary
    points_reward = Column(Integer, default=0, nullable=False)
    requirement_type = Column(String(50), nullable=False)  # e.g., 'total_analyses', 'login_streak', 'total_points'
    requirement_value = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    user_achievements = relationship('UserAchievement', back_populates='achievement')


class UserAchievement(Base):
    """User achievement progress and unlocks"""
    __tablename__ = 'user_achievements'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    achievement_id = Column(Integer, ForeignKey('achievements.id'), nullable=False, index=True)
    user_points_id = Column(Integer, ForeignKey('user_points.id'), nullable=False, index=True)
    progress = Column(Integer, default=0, nullable=False)
    is_unlocked = Column(Boolean, default=False, nullable=False)
    unlocked_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    achievement = relationship('Achievement', back_populates='user_achievements')
    user_points = relationship('UserPoints', back_populates='achievements')
    
    # Unique constraint: one achievement per user
    __table_args__ = (
        {'sqlite_autoincrement': True} if not _use_unicode else {},
    )

