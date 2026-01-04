"""
Search service for global search functionality
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from backend.models import SentimentHistory, User
import logging

logger = logging.getLogger(__name__)


class SearchService:
    """Service for searching across different data types"""
    
    @staticmethod
    def search_history(
        db: Session,
        user_id: int,
        query: str,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Search in sentiment history"""
        filters = filters or {}
        
        # Build query
        q = db.query(SentimentHistory).filter(SentimentHistory.user_id == user_id)
        
        # Text search
        if query:
            search_term = f"%{query}%"
            q = q.filter(
                or_(
                    SentimentHistory.text.ilike(search_term),
                    SentimentHistory.text_preview.ilike(search_term),
                    SentimentHistory.verdict.ilike(search_term)
                )
            )
        
        # Apply filters
        if filters.get('sentiment'):
            if filters['sentiment'] == 'positive':
                q = q.filter(SentimentHistory.is_positive == True)
            elif filters['sentiment'] == 'negative':
                q = q.filter(SentimentHistory.is_positive == False)
        
        if filters.get('analysis_type'):
            # Note: analysis_type might be stored in result_data JSON
            # For now, we'll search in text if needed
            pass
        
        if filters.get('date_from'):
            q = q.filter(SentimentHistory.created_at >= filters['date_from'])
        
        if filters.get('date_to'):
            q = q.filter(SentimentHistory.created_at <= filters['date_to'])
        
        # Limit results
        limit = filters.get('limit', 50)
        results = q.order_by(SentimentHistory.created_at.desc()).limit(limit).all()
        
        return [
            {
                'id': r.id,
                'type': 'history',
                'text': r.text_preview or r.text[:100],
                'sentiment': r.sentiment_category,
                'score': r.score,
                'created_at': r.created_at.isoformat() if r.created_at else None,
                'url': f'/history'
            }
            for r in results
        ]
    
    @staticmethod
    def search_all(
        db: Session,
        user_id: int,
        query: str,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Search across all data types"""
        results = {
            'history': [],
            'total': 0
        }
        
        # Search history
        history_results = SearchService.search_history(db, user_id, query, filters)
        results['history'] = history_results
        results['total'] = len(history_results)
        
        return results

