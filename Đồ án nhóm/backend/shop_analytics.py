"""
Shop Analytics - Phân tích và báo cáo cho shop owners
Tổng hợp đánh giá từ nhiều nguồn và đưa ra insights
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import backend.ai_utils as ai

logger = logging.getLogger(__name__)


class ShopAnalytics:
    """Phân tích và báo cáo cho shop owners"""
    
    def __init__(self):
        pass
    
    def generate_shop_report(self, products_data: List[Dict[str, Any]], 
                            time_range: Optional[str] = "30d") -> Dict[str, Any]:
        """
        Tạo báo cáo tổng hợp cho shop
        
        Args:
            products_data: List các sản phẩm với dữ liệu đánh giá
            time_range: Khoảng thời gian ("7d", "30d", "90d", "all")
        
        Returns:
            Dict với báo cáo chi tiết
        """
        try:
            # Tổng hợp dữ liệu
            summary = self._calculate_summary(products_data)
            
            # Phân tích theo thời gian
            trends = self._analyze_trends(products_data, time_range)
            
            # Top products
            top_products = self._get_top_products(products_data)
            
            # Issues và improvements
            issues = self._identify_issues(products_data)
            improvements = self._suggest_improvements(products_data, issues)
            
            # Sentiment analysis tổng hợp
            overall_sentiment = self._calculate_overall_sentiment(products_data)
            
            # Rating distribution tổng hợp
            overall_rating_dist = self._calculate_overall_rating_dist(products_data)
            
            # Key metrics
            metrics = self._calculate_key_metrics(products_data)
            
            return {
                "summary": summary,
                "metrics": metrics,
                "trends": trends,
                "top_products": top_products,
                "issues": issues,
                "improvements": improvements,
                "overall_sentiment": overall_sentiment,
                "overall_rating_distribution": overall_rating_dist,
                "generated_at": datetime.now().isoformat(),
                "time_range": time_range
            }
        except Exception as e:
            logger.exception("Error generating shop report")
            return {"error": str(e)}
    
    def _calculate_summary(self, products_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Tính tổng hợp tổng quan"""
        total_products = len(products_data)
        total_reviews = sum(p.get("total_reviews", 0) for p in products_data)
        
        # Tính điểm trung bình
        ratings = [p.get("avg_rating", 0) for p in products_data if p.get("avg_rating")]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0
        
        # Tổng hợp sentiment
        total_positive = sum(p.get("sentiment_counts", {}).get("positive", 0) for p in products_data)
        total_negative = sum(p.get("sentiment_counts", {}).get("negative", 0) for p in products_data)
        total_neutral = sum(p.get("sentiment_counts", {}).get("neutral", 0) for p in products_data)
        
        total_sentiment = total_positive + total_negative + total_neutral
        if total_sentiment > 0:
            positive_pct = (total_positive / total_sentiment) * 100
            negative_pct = (total_negative / total_sentiment) * 100
        else:
            positive_pct = negative_pct = 0
        
        return {
            "total_products": total_products,
            "total_reviews": total_reviews,
            "avg_rating": round(avg_rating, 2),
            "positive_percentage": round(positive_pct, 2),
            "negative_percentage": round(negative_pct, 2),
            "sentiment_counts": {
                "positive": total_positive,
                "negative": total_negative,
                "neutral": total_neutral
            }
        }
    
    def _calculate_key_metrics(self, products_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Tính các chỉ số quan trọng"""
        metrics = {
            "average_rating": 0.0,
            "total_reviews": 0,
            "reviews_per_product": 0.0,
            "positive_rate": 0.0,
            "negative_rate": 0.0,
            "products_with_low_rating": 0,  # < 3.5
            "products_with_high_rating": 0,  # >= 4.5
            "response_rate": 0.0  # Tỷ lệ có comment/response
        }
        
        if not products_data:
            return metrics
        
        total_products = len(products_data)
        total_reviews = sum(p.get("total_reviews", 0) for p in products_data)
        ratings = [p.get("avg_rating", 0) for p in products_data if p.get("avg_rating")]
        
        if ratings:
            metrics["average_rating"] = round(sum(ratings) / len(ratings), 2)
        
        metrics["total_reviews"] = total_reviews
        metrics["reviews_per_product"] = round(total_reviews / total_products, 2) if total_products > 0 else 0
        
        # Tính positive/negative rate
        total_positive = sum(p.get("sentiment_counts", {}).get("positive", 0) for p in products_data)
        total_negative = sum(p.get("sentiment_counts", {}).get("negative", 0) for p in products_data)
        total_sentiment = total_positive + total_negative
        if total_sentiment > 0:
            metrics["positive_rate"] = round((total_positive / total_sentiment) * 100, 2)
            metrics["negative_rate"] = round((total_negative / total_sentiment) * 100, 2)
        
        # Đếm products theo rating
        for product in products_data:
            rating = product.get("avg_rating", 0)
            if rating < 3.5:
                metrics["products_with_low_rating"] += 1
            elif rating >= 4.5:
                metrics["products_with_high_rating"] += 1
        
        # Response rate (reviews có comment)
        total_with_comments = sum(p.get("reviews_with_comments", 0) for p in products_data)
        if total_reviews > 0:
            metrics["response_rate"] = round((total_with_comments / total_reviews) * 100, 2)
        
        return metrics
    
    def _analyze_trends(self, products_data: List[Dict[str, Any]], 
                       time_range: str) -> Dict[str, Any]:
        """Phân tích xu hướng theo thời gian"""
        # TODO: Implement time-based trend analysis when we have timestamp data
        # For now, return basic structure
        return {
            "rating_trend": "stable",  # "improving", "declining", "stable"
            "sentiment_trend": "stable",
            "review_volume_trend": "stable",
            "period": time_range
        }
    
    def _get_top_products(self, products_data: List[Dict[str, Any]], 
                         limit: int = 10) -> List[Dict[str, Any]]:
        """Lấy top products theo điểm đánh giá"""
        # Sắp xếp theo điểm trung bình và số lượng reviews
        scored_products = []
        for product in products_data:
            rating = product.get("avg_rating", 0)
            reviews = product.get("total_reviews", 0)
            # Score = rating * log(reviews + 1) để cân bằng
            import math
            score = rating * math.log(reviews + 1)
            scored_products.append({
                "product": product,
                "score": score
            })
        
        scored_products.sort(key=lambda x: x["score"], reverse=True)
        
        return [
            {
                "item_id": p["product"].get("item_id"),
                "product_url": p["product"].get("product_url"),
                "avg_rating": p["product"].get("avg_rating", 0),
                "total_reviews": p["product"].get("total_reviews", 0),
                "sentiment_percentage": p["product"].get("sentiment_percentages", {}),
                "score": round(p["score"], 2)
            }
            for p in scored_products[:limit]
        ]
    
    def _identify_issues(self, products_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Xác định các vấn đề cần cải thiện"""
        issues = []
        
        for product in products_data:
            item_id = product.get("item_id")
            avg_rating = product.get("avg_rating", 0)
            negative_pct = product.get("sentiment_percentages", {}).get("negative", 0)
            rating_dist = product.get("rating_distribution", {})
            
            product_issues = []
            
            # Issue: Rating thấp
            if avg_rating < 3.5:
                product_issues.append({
                    "type": "low_rating",
                    "severity": "high" if avg_rating < 3.0 else "medium",
                    "message": f"Điểm đánh giá thấp ({avg_rating}/5 sao)",
                    "suggestion": "Cần cải thiện chất lượng sản phẩm hoặc dịch vụ"
                })
            
            # Issue: Tỷ lệ negative cao
            if negative_pct >= 30:
                product_issues.append({
                    "type": "high_negative_sentiment",
                    "severity": "high" if negative_pct >= 50 else "medium",
                    "message": f"Tỷ lệ đánh giá tiêu cực cao ({negative_pct}%)",
                    "suggestion": "Cần xem xét và giải quyết các vấn đề khách hàng phản ánh"
                })
            
            # Issue: Nhiều 1-2 sao
            if rating_dist:
                low_ratings = rating_dist.get(1, 0) + rating_dist.get(2, 0)
                total = sum(rating_dist.values())
                if total > 0 and (low_ratings / total) >= 0.2:
                    product_issues.append({
                        "type": "high_low_ratings",
                        "severity": "high" if (low_ratings / total) >= 0.3 else "medium",
                        "message": f"Nhiều đánh giá 1-2 sao ({low_ratings}/{total})",
                        "suggestion": "Cần phân tích và giải quyết các vấn đề cụ thể"
                    })
            
            if product_issues:
                issues.append({
                    "product_id": item_id,
                    "product_url": product.get("product_url"),
                    "issues": product_issues
                })
        
        return issues
    
    def _suggest_improvements(self, products_data: List[Dict[str, Any]], 
                             issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Đề xuất cải thiện"""
        improvements = []
        
        # Phân tích từ issues
        issue_types = Counter()
        for issue_group in issues:
            for issue in issue_group.get("issues", []):
                issue_types[issue.get("type")] += 1
        
        # Đề xuất dựa trên loại issue phổ biến
        if issue_types.get("low_rating", 0) > 0:
            improvements.append({
                "category": "Chất lượng sản phẩm",
                "priority": "high",
                "suggestions": [
                    "Kiểm tra và cải thiện chất lượng sản phẩm",
                    "Đảm bảo mô tả sản phẩm chính xác",
                    "Cải thiện quy trình đóng gói và vận chuyển"
                ]
            })
        
        if issue_types.get("high_negative_sentiment", 0) > 0:
            improvements.append({
                "category": "Dịch vụ khách hàng",
                "priority": "high",
                "suggestions": [
                    "Phản hồi nhanh chóng các đánh giá tiêu cực",
                    "Giải quyết các vấn đề khách hàng phản ánh",
                    "Cải thiện quy trình hỗ trợ khách hàng"
                ]
            })
        
        # Đề xuất chung
        total_products = len(products_data)
        low_rating_products = sum(1 for p in products_data if p.get("avg_rating", 0) < 3.5)
        
        if low_rating_products / total_products >= 0.3 if total_products > 0 else False:
            improvements.append({
                "category": "Tổng thể",
                "priority": "medium",
                "suggestions": [
                    "Xem xét lại toàn bộ danh mục sản phẩm",
                    "Tập trung vào các sản phẩm có đánh giá thấp",
                    "Thu thập feedback chi tiết từ khách hàng"
                ]
            })
        
        return improvements
    
    def _calculate_overall_sentiment(self, products_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Tính sentiment tổng hợp"""
        total_positive = sum(p.get("sentiment_counts", {}).get("positive", 0) for p in products_data)
        total_negative = sum(p.get("sentiment_counts", {}).get("negative", 0) for p in products_data)
        total_neutral = sum(p.get("sentiment_counts", {}).get("neutral", 0) for p in products_data)
        total = total_positive + total_negative + total_neutral
        
        if total > 0:
            return {
                "positive": {
                    "count": total_positive,
                    "percentage": round((total_positive / total) * 100, 2)
                },
                "negative": {
                    "count": total_negative,
                    "percentage": round((total_negative / total) * 100, 2)
                },
                "neutral": {
                    "count": total_neutral,
                    "percentage": round((total_neutral / total) * 100, 2)
                },
                "total": total
            }
        return {"positive": {"count": 0, "percentage": 0}, 
                "negative": {"count": 0, "percentage": 0},
                "neutral": {"count": 0, "percentage": 0},
                "total": 0}
    
    def _calculate_overall_rating_dist(self, products_data: List[Dict[str, Any]]) -> Dict[int, int]:
        """Tính phân bố rating tổng hợp"""
        overall_dist = defaultdict(int)
        
        for product in products_data:
            rating_dist = product.get("rating_distribution", {})
            for rating, count in rating_dist.items():
                overall_dist[rating] += count
        
        return dict(overall_dist)


# Singleton instance
_shop_analytics = None

def get_shop_analytics() -> ShopAnalytics:
    """Get singleton instance"""
    global _shop_analytics
    if _shop_analytics is None:
        _shop_analytics = ShopAnalytics()
    return _shop_analytics

