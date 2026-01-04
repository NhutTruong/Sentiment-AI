"""
Alert System - Notify shop owners about issues and important changes
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class AlertLevel(str, Enum):
    """Alert severity levels"""
    CRITICAL = "critical"  # Immediate action required
    HIGH = "high"  # Important issue
    MEDIUM = "medium"  # Should be addressed
    LOW = "low"  # Informational
    INFO = "info"  # General information


class AlertType(str, Enum):
    """Types of alerts"""
    LOW_RATING = "low_rating"
    HIGH_NEGATIVE_SENTIMENT = "high_negative_sentiment"
    RATING_DROP = "rating_drop"
    SENTIMENT_DECLINE = "sentiment_decline"
    REVIEW_SPIKE = "review_spike"
    NEW_ISSUE = "new_issue"
    PRODUCT_TRENDING_DOWN = "product_trending_down"


class Alert:
    """Alert object"""
    
    def __init__(self, alert_type: AlertType, level: AlertLevel, 
                 product_url: str, message: str, details: Dict[str, Any],
                 item_id: Optional[str] = None, shop_id: Optional[str] = None):
        self.alert_type = alert_type
        self.level = level
        self.product_url = product_url
        self.item_id = item_id
        self.shop_id = shop_id
        self.message = message
        self.details = details
        self.timestamp = datetime.now()
        self.acknowledged = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "alert_type": self.alert_type.value,
            "level": self.level.value,
            "product_url": self.product_url,
            "item_id": self.item_id,
            "shop_id": self.shop_id,
            "message": self.message,
            "details": self.details,
            "timestamp": self.timestamp.isoformat(),
            "acknowledged": self.acknowledged
        }


class AlertSystem:
    """System for generating and managing alerts"""
    
    def __init__(self):
        self.alert_history: List[Alert] = []
        # Thresholds
        self.thresholds = {
            "low_rating": 3.5,  # Alert if rating below this
            "high_negative_pct": 30.0,  # Alert if negative sentiment > 30%
            "rating_drop": 0.5,  # Alert if rating drops by this amount
            "sentiment_drop": 10.0,  # Alert if positive sentiment drops by this %
        }
    
    def analyze_product(self, product_data: Dict[str, Any], 
                       previous_data: Optional[Dict[str, Any]] = None) -> List[Alert]:
        """Analyze product data and generate alerts"""
        alerts = []
        
        try:
            # Check current state alerts
            current_alerts = self._check_current_state(product_data)
            alerts.extend(current_alerts)
            
            # Check trend alerts (if previous data available)
            if previous_data:
                trend_alerts = self._check_trends(product_data, previous_data)
                alerts.extend(trend_alerts)
            
            # Store alerts
            self.alert_history.extend(alerts)
            
            return alerts
        except Exception as e:
            logger.exception("Error analyzing product for alerts")
            return []
    
    def _check_current_state(self, product_data: Dict[str, Any]) -> List[Alert]:
        """Check current product state for issues"""
        alerts = []
        
        avg_rating = product_data.get("avg_rating", 0)
        sentiment_pct = product_data.get("sentiment_percentages", {})
        negative_pct = sentiment_pct.get("negative", 0)
        product_url = product_data.get("product_url", "")
        item_id = product_data.get("item_id")
        shop_id = product_data.get("shop_id")
        
        # Low rating alert
        if avg_rating > 0 and avg_rating < self.thresholds["low_rating"]:
            alerts.append(Alert(
                alert_type=AlertType.LOW_RATING,
                level=AlertLevel.HIGH if avg_rating < 3.0 else AlertLevel.MEDIUM,
                product_url=product_url,
                item_id=item_id,
                shop_id=shop_id,
                message=f"Điểm đánh giá thấp: {avg_rating}/5 sao",
                details={
                    "current_rating": avg_rating,
                    "threshold": self.thresholds["low_rating"],
                    "recommendation": "Cần cải thiện chất lượng sản phẩm hoặc dịch vụ"
                }
            ))
        
        # High negative sentiment alert
        if negative_pct >= self.thresholds["high_negative_pct"]:
            alerts.append(Alert(
                alert_type=AlertType.HIGH_NEGATIVE_SENTIMENT,
                level=AlertLevel.CRITICAL if negative_pct >= 50 else AlertLevel.HIGH,
                product_url=product_url,
                item_id=item_id,
                shop_id=shop_id,
                message=f"Tỷ lệ đánh giá tiêu cực cao: {negative_pct}%",
                details={
                    "negative_percentage": negative_pct,
                    "threshold": self.thresholds["high_negative_pct"],
                    "recommendation": "Cần xem xét và giải quyết các vấn đề khách hàng phản ánh ngay lập tức"
                }
            ))
        
        return alerts
    
    def _check_trends(self, current_data: Dict[str, Any], 
                      previous_data: Dict[str, Any]) -> List[Alert]:
        """Check for negative trends"""
        alerts = []
        
        current_rating = current_data.get("avg_rating", 0)
        previous_rating = previous_data.get("avg_rating", 0)
        
        current_sentiment = current_data.get("sentiment_percentages", {})
        previous_sentiment = previous_data.get("sentiment_percentages", {})
        
        current_positive = current_sentiment.get("positive", 0)
        previous_positive = previous_sentiment.get("positive", 0)
        
        product_url = current_data.get("product_url", "")
        item_id = current_data.get("item_id")
        shop_id = current_data.get("shop_id")
        
        # Rating drop alert
        if current_rating > 0 and previous_rating > 0:
            rating_drop = previous_rating - current_rating
            if rating_drop >= self.thresholds["rating_drop"]:
                alerts.append(Alert(
                    alert_type=AlertType.RATING_DROP,
                    level=AlertLevel.HIGH if rating_drop >= 1.0 else AlertLevel.MEDIUM,
                    product_url=product_url,
                    item_id=item_id,
                    shop_id=shop_id,
                    message=f"Điểm đánh giá giảm: {previous_rating} → {current_rating} ({rating_drop:.2f} điểm)",
                    details={
                        "previous_rating": previous_rating,
                        "current_rating": current_rating,
                        "drop": rating_drop,
                        "recommendation": "Cần phân tích nguyên nhân và có biện pháp khắc phục"
                    }
                ))
        
        # Sentiment decline alert
        if current_positive > 0 and previous_positive > 0:
            sentiment_drop = previous_positive - current_positive
            if sentiment_drop >= self.thresholds["sentiment_drop"]:
                alerts.append(Alert(
                    alert_type=AlertType.SENTIMENT_DECLINE,
                    level=AlertLevel.MEDIUM,
                    product_url=product_url,
                    item_id=item_id,
                    shop_id=shop_id,
                    message=f"Tỷ lệ đánh giá tích cực giảm: {previous_positive}% → {current_positive}% ({sentiment_drop:.1f}%)",
                    details={
                        "previous_positive": previous_positive,
                        "current_positive": current_positive,
                        "drop": sentiment_drop,
                        "recommendation": "Cần xem xét các đánh giá gần đây để tìm nguyên nhân"
                    }
                ))
        
        return alerts
    
    def get_alerts(self, shop_id: Optional[str] = None, 
                   item_id: Optional[str] = None,
                   level: Optional[AlertLevel] = None,
                   unacknowledged_only: bool = True) -> List[Dict[str, Any]]:
        """Get alerts with filters"""
        alerts = self.alert_history
        
        if shop_id:
            alerts = [a for a in alerts if a.shop_id == shop_id]
        if item_id:
            alerts = [a for a in alerts if a.item_id == item_id]
        if level:
            alerts = [a for a in alerts if a.level == level]
        if unacknowledged_only:
            alerts = [a for a in alerts if not a.acknowledged]
        
        # Sort by timestamp (newest first)
        alerts.sort(key=lambda x: x.timestamp, reverse=True)
        
        return [a.to_dict() for a in alerts]
    
    def acknowledge_alert(self, alert_id: Optional[int] = None, 
                        product_url: Optional[str] = None) -> bool:
        """Mark alert as acknowledged"""
        try:
            if alert_id is not None and alert_id < len(self.alert_history):
                self.alert_history[alert_id].acknowledged = True
                return True
            elif product_url:
                for alert in self.alert_history:
                    if alert.product_url == product_url and not alert.acknowledged:
                        alert.acknowledged = True
                return True
            return False
        except Exception as e:
            logger.exception("Error acknowledging alert")
            return False


# Singleton instance
_alert_system = None

def get_alert_system() -> AlertSystem:
    """Get singleton instance"""
    global _alert_system
    if _alert_system is None:
        _alert_system = AlertSystem()
    return _alert_system

