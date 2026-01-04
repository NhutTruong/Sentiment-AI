"""
Gamification service - Core logic for points, achievements, streaks, leaderboard
"""
from sqlalchemy.orm import Session
from sqlalchemy import desc, func, and_
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

from backend.models_gamification import UserPoints, Achievement, UserAchievement
from backend.models import User

logger = logging.getLogger(__name__)


class GamificationService:
    """Service for managing gamification features"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_or_create_user_points(self, user_id: int) -> UserPoints:
        """Get or create UserPoints for a user"""
        user_points = self.db.query(UserPoints).filter(UserPoints.user_id == user_id).first()
        if not user_points:
            user_points = UserPoints(
                user_id=user_id,
                total_points=0,
                current_login_streak=0,
                longest_login_streak=0,
                current_analysis_streak=0,
                longest_analysis_streak=0
            )
            self.db.add(user_points)
            self.db.commit()
            self.db.refresh(user_points)
        return user_points
    
    def add_points(self, user_id: int, points: int, reason: str = None):
        """Add points to user"""
        user_points = self.get_or_create_user_points(user_id)
        user_points.total_points += points
        user_points.updated_at = datetime.utcnow()
        self.db.commit()
        logger.info(f"Added {points} points to user {user_id} (reason: {reason})")
        return user_points
    
    def record_login(self, user_id: int):
        """Record user login and update streak"""
        user_points = self.get_or_create_user_points(user_id)
        today = datetime.utcnow().date()
        last_login = user_points.last_login_date.date() if user_points.last_login_date else None
        
        if last_login:
            yesterday = (today - timedelta(days=1))
            if last_login == yesterday:
                # Continue streak
                user_points.current_login_streak += 1
            elif last_login == today:
                # Already logged in today
                pass
            else:
                # Streak broken
                user_points.current_login_streak = 1
        else:
            # First login
            user_points.current_login_streak = 1
        
        # Update longest streak
        if user_points.current_login_streak > user_points.longest_login_streak:
            user_points.longest_login_streak = user_points.current_login_streak
        
        user_points.last_login_date = datetime.utcnow()
        user_points.updated_at = datetime.utcnow()
        self.db.commit()
        
        # Award points for login
        self.add_points(user_id, 10, "Daily login")
        
        # Check achievements
        self.check_achievements(user_id)
        
        return user_points
    
    def record_analysis(self, user_id: int, reviews_count: int = 1):
        """Record analysis activity"""
        user_points = self.get_or_create_user_points(user_id)
        user_points.total_analyses += 1
        user_points.total_reviews_analyzed += reviews_count
        
        today = datetime.utcnow().date()
        last_analysis = user_points.last_analysis_date.date() if user_points.last_analysis_date else None
        
        if last_analysis:
            yesterday = (today - timedelta(days=1))
            if last_analysis == yesterday:
                # Continue streak
                user_points.current_analysis_streak += 1
            elif last_analysis == today:
                # Already analyzed today
                pass
            else:
                # Streak broken
                user_points.current_analysis_streak = 1
        else:
            # First analysis
            user_points.current_analysis_streak = 1
        
        # Update longest streak
        if user_points.current_analysis_streak > user_points.longest_analysis_streak:
            user_points.longest_analysis_streak = user_points.current_analysis_streak
        
        user_points.last_analysis_date = datetime.utcnow()
        user_points.updated_at = datetime.utcnow()
        self.db.commit()
        
        # Award points
        points = 5 + (reviews_count * 2)  # Base 5 + 2 per review
        self.add_points(user_id, points, "Analysis completed")
        
        # Check achievements
        self.check_achievements(user_id)
        
        return user_points
    
    def record_comparison(self, user_id: int):
        """Record product comparison"""
        user_points = self.get_or_create_user_points(user_id)
        user_points.total_comparisons += 1
        user_points.updated_at = datetime.utcnow()
        self.db.commit()
        
        # Award points
        self.add_points(user_id, 15, "Product comparison")
        
        # Check achievements
        self.check_achievements(user_id)
        
        return user_points
    
    def record_export(self, user_id: int):
        """Record report export"""
        user_points = self.get_or_create_user_points(user_id)
        user_points.total_exports += 1
        user_points.updated_at = datetime.utcnow()
        self.db.commit()
        
        # Award points
        self.add_points(user_id, 10, "Report exported")
        
        return user_points
    
    def record_share(self, user_id: int):
        """Record sharing activity"""
        user_points = self.get_or_create_user_points(user_id)
        user_points.total_shares += 1
        user_points.updated_at = datetime.utcnow()
        self.db.commit()
        
        # Award points
        self.add_points(user_id, 5, "Content shared")
        
        # Check achievements
        self.check_achievements(user_id)
        
        return user_points
    
    def check_achievements(self, user_id: int):
        """Check and unlock achievements for a user"""
        user_points = self.get_or_create_user_points(user_id)
        achievements = self.db.query(Achievement).filter(Achievement.is_active == True).all()
        
        unlocked_count = 0
        for achievement in achievements:
            user_achievement = self.db.query(UserAchievement).filter(
                and_(
                    UserAchievement.user_id == user_id,
                    UserAchievement.achievement_id == achievement.id
                )
            ).first()
            
            if not user_achievement:
                user_achievement = UserAchievement(
                    user_id=user_id,
                    achievement_id=achievement.id,
                    user_points_id=user_points.id,
                    progress=0,
                    is_unlocked=False
                )
                self.db.add(user_achievement)
            
            if user_achievement.is_unlocked:
                continue
            
            # Check requirement
            requirement_met = False
            current_progress = 0
            
            if achievement.requirement_type == 'total_analyses':
                current_progress = user_points.total_analyses
                requirement_met = current_progress >= achievement.requirement_value
            elif achievement.requirement_type == 'total_points':
                current_progress = user_points.total_points
                requirement_met = current_progress >= achievement.requirement_value
            elif achievement.requirement_type == 'login_streak':
                current_progress = user_points.current_login_streak
                requirement_met = current_progress >= achievement.requirement_value
            elif achievement.requirement_type == 'analysis_streak':
                current_progress = user_points.current_analysis_streak
                requirement_met = current_progress >= achievement.requirement_value
            elif achievement.requirement_type == 'total_comparisons':
                current_progress = user_points.total_comparisons
                requirement_met = current_progress >= achievement.requirement_value
            elif achievement.requirement_type == 'total_shares':
                current_progress = user_points.total_shares
                requirement_met = current_progress >= achievement.requirement_value
            
            user_achievement.progress = current_progress
            
            if requirement_met and not user_achievement.is_unlocked:
                # Unlock achievement
                user_achievement.is_unlocked = True
                user_achievement.unlocked_at = datetime.utcnow()
                
                # Award points
                if achievement.points_reward > 0:
                    self.add_points(user_id, achievement.points_reward, f"Achievement: {achievement.name}")
                
                unlocked_count += 1
                logger.info(f"Unlocked achievement '{achievement.name}' for user {user_id}")
        
        self.db.commit()
        return unlocked_count
    
    def get_user_stats(self, user_id: int) -> Dict:
        """Get user gamification statistics"""
        user_points = self.get_or_create_user_points(user_id)
        
        # Calculate rank
        rank = self.db.query(func.count(UserPoints.id)).filter(
            UserPoints.total_points > user_points.total_points
        ).scalar() + 1
        
        # Get achievements
        total_achievements = self.db.query(Achievement).filter(Achievement.is_active == True).count()
        unlocked_achievements = self.db.query(UserAchievement).filter(
            and_(
                UserAchievement.user_id == user_id,
                UserAchievement.is_unlocked == True
            )
        ).count()
        
        achievements_progress = (unlocked_achievements / total_achievements * 100) if total_achievements > 0 else 0
        
        return {
            'user_id': user_id,
            'total_points': user_points.total_points,
            'rank': rank,
            'total_analyses': user_points.total_analyses,
            'total_reviews_analyzed': user_points.total_reviews_analyzed,
            'total_comparisons': user_points.total_comparisons,
            'total_exports': user_points.total_exports,
            'total_shares': user_points.total_shares,
            'current_login_streak': user_points.current_login_streak,
            'longest_login_streak': user_points.longest_login_streak,
            'current_analysis_streak': user_points.current_analysis_streak,
            'longest_analysis_streak': user_points.longest_analysis_streak,
            'achievements_unlocked': unlocked_achievements,
            'achievements_total': total_achievements,
            'achievements_progress': round(achievements_progress, 1)
        }
    
    def get_user_achievements(self, user_id: int) -> List[Dict]:
        """Get all achievements with user progress"""
        achievements = self.db.query(Achievement).filter(Achievement.is_active == True).order_by(
            Achievement.rarity, Achievement.requirement_value
        ).all()
        
        result = []
        for achievement in achievements:
            user_achievement = self.db.query(UserAchievement).filter(
                and_(
                    UserAchievement.user_id == user_id,
                    UserAchievement.achievement_id == achievement.id
                )
            ).first()
            
            progress = user_achievement.progress if user_achievement else 0
            is_unlocked = user_achievement.is_unlocked if user_achievement else False
            
            progress_percentage = (progress / achievement.requirement_value * 100) if achievement.requirement_value > 0 else 0
            
            result.append({
                'id': achievement.id,
                'name': achievement.name,
                'description': achievement.description,
                'icon': achievement.icon,
                'rarity': achievement.rarity,
                'points_reward': achievement.points_reward,
                'requirement': achievement.requirement_value,
                'progress': progress,
                'progress_percentage': round(progress_percentage, 1),
                'is_unlocked': is_unlocked,
                'unlocked_at': user_achievement.unlocked_at.isoformat() if user_achievement and user_achievement.unlocked_at else None
            })
        
        return result
    
    def get_leaderboard(self, time_range: str = 'all_time', limit: int = 100) -> List[Dict]:
        """Get leaderboard"""
        query = self.db.query(
            UserPoints.user_id,
            UserPoints.total_points,
            UserPoints.total_analyses,
            UserPoints.current_login_streak,
            func.row_number().over(order_by=desc(UserPoints.total_points)).label('rank')
        )
        
        if time_range == 'weekly':
            week_ago = datetime.utcnow() - timedelta(days=7)
            query = query.filter(UserPoints.updated_at >= week_ago)
        elif time_range == 'monthly':
            month_ago = datetime.utcnow() - timedelta(days=30)
            query = query.filter(UserPoints.updated_at >= month_ago)
        
        results = query.order_by(desc(UserPoints.total_points)).limit(limit).all()
        
        leaderboard = []
        for idx, row in enumerate(results, 1):
            leaderboard.append({
                'user_id': row.user_id,
                'total_points': row.total_points,
                'total_analyses': row.total_analyses,
                'current_login_streak': row.current_login_streak,
                'rank': idx
            })
        
        return leaderboard

