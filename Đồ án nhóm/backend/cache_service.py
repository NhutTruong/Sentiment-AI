"""
Cache Service - Redis-based caching for improved performance
Uses centralized redis_service for connection management
"""

import os
import logging
from typing import Optional, Any, Dict
import json
import hashlib
from datetime import timedelta

logger = logging.getLogger(__name__)

# Import centralized Redis service
from backend.redis_service import get_redis_client, is_redis_available


class CacheService:
    """Service for caching API responses and analysis results"""
    
    def __init__(self):
        self.redis_client = None
        self.enabled = False
        
        # Use centralized Redis service
        if is_redis_available():
            try:
                self.redis_client = get_redis_client()
                if self.redis_client:
                    # Test connection
                    self.redis_client.ping()
                    self.enabled = True
                    logger.info("Redis cache enabled via centralized service")
                else:
                    self.enabled = False
            except Exception as e:
                logger.warning(f"Redis cache initialization failed: {e}. Caching disabled.")
                self.enabled = False
        else:
            logger.warning("Redis not available. Caching disabled.")
    
    def _generate_key(self, prefix: str, *args, **kwargs) -> str:
        """Generate cache key from arguments"""
        key_data = {
            "args": args,
            "kwargs": kwargs
        }
        key_str = json.dumps(key_data, sort_keys=True)
        key_hash = hashlib.md5(key_str.encode()).hexdigest()
        return f"{prefix}:{key_hash}"
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if not self.enabled or not self.redis_client:
            return None
        
        try:
            value = self.redis_client.get(key)
            if value:
                # Handle both string and bytes responses
                if isinstance(value, bytes):
                    value = value.decode('utf-8')
                return json.loads(value)
            return None
        except Exception as e:
            logger.warning(f"Cache get error: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Set value in cache with TTL (seconds)"""
        if not self.enabled or not self.redis_client:
            return False
        
        try:
            value_str = json.dumps(value, ensure_ascii=False, default=str)
            self.redis_client.setex(key, ttl, value_str)
            return True
        except Exception as e:
            logger.warning(f"Cache set error: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Delete key from cache"""
        if not self.enabled or not self.redis_client:
            return False
        
        try:
            self.redis_client.delete(key)
            return True
        except Exception as e:
            logger.warning(f"Cache delete error: {e}")
            return False
    
    def get_or_set(self, key: str, func, ttl: int = 3600, *args, **kwargs) -> Any:
        """Get from cache or compute and set"""
        value = self.get(key)
        if value is not None:
            return value
        
        # Compute value
        value = func(*args, **kwargs)
        if value is not None:
            self.set(key, value, ttl)
        
        return value
    
    def cache_product_analysis(self, product_url: str, analysis_data: Dict[str, Any], ttl: int = 1800) -> bool:
        """Cache product analysis result"""
        key = self._generate_key("product_analysis", product_url=product_url)
        return self.set(key, analysis_data, ttl)
    
    def get_cached_product_analysis(self, product_url: str) -> Optional[Dict[str, Any]]:
        """Get cached product analysis"""
        key = self._generate_key("product_analysis", product_url=product_url)
        return self.get(key)
    
    def invalidate_product_cache(self, product_url: str) -> bool:
        """Invalidate cache for a product"""
        key = self._generate_key("product_analysis", product_url=product_url)
        return self.delete(key)
    
    def cache_recommendation(self, product_url: str, recommendation: Dict[str, Any], ttl: int = 1800) -> bool:
        """Cache recommendation result"""
        key = self._generate_key("recommendation", product_url=product_url)
        return self.set(key, recommendation, ttl)
    
    def get_cached_recommendation(self, product_url: str) -> Optional[Dict[str, Any]]:
        """Get cached recommendation"""
        key = self._generate_key("recommendation", product_url=product_url)
        return self.get(key)
    
    # === Sentiment Analysis Caching ===
    def cache_sentiment(self, text: str, engine: str, result: Dict[str, Any], ttl: int = 3600) -> bool:
        """Cache sentiment analysis result"""
        key = self._generate_key("sentiment", text=text, engine=engine)
        return self.set(key, result, ttl)
    
    def get_cached_sentiment(self, text: str, engine: str) -> Optional[Dict[str, Any]]:
        """Get cached sentiment analysis result"""
        key = self._generate_key("sentiment", text=text, engine=engine)
        return self.get(key)
    
    # === RAG Search Caching ===
    def cache_rag_search(self, query: str, top_k: int, results: list, ttl: int = 1800) -> bool:
        """Cache RAG search results"""
        key = self._generate_key("rag_search", query=query, top_k=top_k)
        return self.set(key, results, ttl)
    
    def get_cached_rag_search(self, query: str, top_k: int) -> Optional[list]:
        """Get cached RAG search results"""
        key = self._generate_key("rag_search", query=query, top_k=top_k)
        return self.get(key)
    
    # === Keywords Extraction Caching ===
    def cache_keywords(self, text: str, top_n: int, keywords: list, ttl: int = 3600) -> bool:
        """Cache extracted keywords"""
        key = self._generate_key("keywords", text=text, top_n=top_n)
        return self.set(key, keywords, ttl)
    
    def get_cached_keywords(self, text: str, top_n: int) -> Optional[list]:
        """Get cached keywords"""
        key = self._generate_key("keywords", text=text, top_n=top_n)
        return self.get(key)
    
    # === Topic Modeling Caching ===
    def cache_topics(self, texts: list, n_topics: int, result: Dict[str, Any], ttl: int = 3600) -> bool:
        """Cache topic modeling results"""
        # Use hash of texts for key generation
        texts_str = "\n".join(texts) if isinstance(texts, list) else str(texts)
        key = self._generate_key("topics", texts=texts_str, n_topics=n_topics)
        return self.set(key, result, ttl)
    
    def get_cached_topics(self, texts: list, n_topics: int) -> Optional[Dict[str, Any]]:
        """Get cached topic modeling results"""
        texts_str = "\n".join(texts) if isinstance(texts, list) else str(texts)
        key = self._generate_key("topics", texts=texts_str, n_topics=n_topics)
        return self.get(key)
    
    # === Summarization Caching ===
    def cache_summary(self, text: str, max_len: int, summary: str, ttl: int = 3600) -> bool:
        """Cache text summarization"""
        key = self._generate_key("summary", text=text, max_len=max_len)
        return self.set(key, summary, ttl)
    
    def get_cached_summary(self, text: str, max_len: int) -> Optional[str]:
        """Get cached summary"""
        key = self._generate_key("summary", text=text, max_len=max_len)
        return self.get(key)
    
    # === Job Status Tracking ===
    def set_job_status(self, job_id: str, status: Dict[str, Any], ttl: int = 86400) -> bool:
        """Store job status (24 hours default TTL)"""
        key = f"job:{job_id}"
        return self.set(key, status, ttl)
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get job status"""
        key = f"job:{job_id}"
        return self.get(key)
    
    # === Session Management ===
    def set_session(self, session_id: str, session_data: Dict[str, Any], ttl: int = 3600) -> bool:
        """Store session data"""
        key = f"session:{session_id}"
        return self.set(key, session_data, ttl)
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data"""
        key = f"session:{session_id}"
        return self.get(key)
    
    def delete_session(self, session_id: str) -> bool:
        """Delete session"""
        key = f"session:{session_id}"
        return self.delete(key)
    
    # === Chatbot Caching ===
    def cache_chatbot_response(self, query: str, response: Dict[str, Any], ttl: int = 300) -> bool:
        """Cache chatbot response (5 minutes default TTL)"""
        key = f"chatbot:{hashlib.md5(query.encode()).hexdigest()}"
        return self.set(key, response, ttl)
    
    def get_cached_chatbot_response(self, query: str) -> Optional[Dict[str, Any]]:
        """Get cached chatbot response"""
        key = f"chatbot:{hashlib.md5(query.encode()).hexdigest()}"
        return self.get(key)


# Singleton instance
_cache_service = None

def get_cache_service() -> CacheService:
    """Get singleton instance"""
    global _cache_service
    if _cache_service is None:
        _cache_service = CacheService()
    return _cache_service

