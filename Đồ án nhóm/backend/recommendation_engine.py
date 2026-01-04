"""
Recommendation Engine - Đánh giá và đưa ra khuyến nghị mua hàng
Dựa trên phân tích tổng hợp reviews, ratings, sentiment, và các yếu tố khác
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import backend.ai_utils as ai

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """Engine để đánh giá và đưa ra khuyến nghị mua hàng"""
    
    def __init__(self):
        self.min_confidence_score = 0.6  # Điểm tin cậy tối thiểu
        
    def analyze_product(self, product_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Phân tích sản phẩm và đưa ra khuyến nghị
        
        Args:
            product_data: Dữ liệu sản phẩm bao gồm:
                - total_reviews: Tổng số đánh giá
                - avg_rating: Điểm trung bình
                - sentiment_counts: Số lượng sentiment (positive, negative, neutral)
                - sentiment_percentages: Phần trăm sentiment
                - rating_distribution: Phân bố rating (1-5 sao)
                - items: Danh sách reviews chi tiết
                - reviews_with_comments: Số reviews có comment
                - reviews_with_media: Số reviews có ảnh/video
        
        Returns:
            Dict với recommendation và các insights
        """
        try:
            # Tính điểm tổng hợp
            overall_score = self._calculate_overall_score(product_data)
            
            # Phân tích chi tiết
            analysis = self._detailed_analysis(product_data)
            
            # Đưa ra khuyến nghị
            recommendation = self._generate_recommendation(overall_score, analysis, product_data)
            
            # Tổng hợp insights
            insights = self._generate_insights(product_data, analysis)
            
            # Điểm số chi tiết
            score_breakdown = self._calculate_score_breakdown(product_data)
            
            return {
                "recommendation": recommendation,
                "overall_score": overall_score,
                "score_breakdown": score_breakdown,
                "analysis": analysis,
                "insights": insights,
                "confidence": self._calculate_confidence(product_data),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.exception("Error in analyze_product")
            return {
                "recommendation": "Không thể đánh giá",
                "overall_score": 0.0,
                "error": str(e)
            }
    
    def _calculate_overall_score(self, data: Dict[str, Any]) -> float:
        """Tính điểm tổng hợp từ 0-10"""
        scores = []
        
        # 1. Điểm rating (0-4 điểm, max 4)
        avg_rating = data.get("avg_rating", 0)
        if avg_rating:
            rating_score = (avg_rating / 5.0) * 4.0
            scores.append(("rating", rating_score, 4.0))
        
        # 2. Điểm sentiment (0-3 điểm, max 3)
        sentiment_pct = data.get("sentiment_percentages", {})
        positive_pct = sentiment_pct.get("positive", 0) / 100.0
        negative_pct = sentiment_pct.get("negative", 0) / 100.0
        sentiment_score = (positive_pct * 3.0) - (negative_pct * 1.5)
        sentiment_score = max(0, min(3.0, sentiment_score))
        scores.append(("sentiment", sentiment_score, 3.0))
        
        # 3. Điểm số lượng reviews (0-1 điểm, max 1)
        total_reviews = data.get("total_reviews", 0)
        if total_reviews > 0:
            # Càng nhiều reviews càng tốt (log scale)
            review_count_score = min(1.0, (total_reviews / 100.0) * 0.5)
            scores.append(("review_count", review_count_score, 1.0))
        else:
            scores.append(("review_count", 0.0, 1.0))
        
        # 4. Điểm chất lượng reviews (0-1 điểm, max 1)
        reviews_with_comments = data.get("reviews_with_comments", 0)
        reviews_with_media = data.get("reviews_with_media", 0)
        total = total_reviews
        if total > 0:
            comment_ratio = reviews_with_comments / total
            media_ratio = reviews_with_media / total
            quality_score = (comment_ratio * 0.6) + (media_ratio * 0.4)
            scores.append(("quality", quality_score, 1.0))
        else:
            scores.append(("quality", 0.0, 1.0))
        
        # 5. Điểm phân bố rating (0-1 điểm, max 1)
        rating_dist = data.get("rating_distribution", {})
        if rating_dist:
            # Tỷ lệ 4-5 sao so với 1-2 sao
            high_ratings = rating_dist.get(4, 0) + rating_dist.get(5, 0)
            low_ratings = rating_dist.get(1, 0) + rating_dist.get(2, 0)
            total_ratings = sum(rating_dist.values())
            if total_ratings > 0:
                high_ratio = high_ratings / total_ratings
                low_ratio = low_ratings / total_ratings
                distribution_score = high_ratio - (low_ratio * 0.5)
                distribution_score = max(0, min(1.0, distribution_score))
                scores.append(("distribution", distribution_score, 1.0))
            else:
                scores.append(("distribution", 0.0, 1.0))
        else:
            scores.append(("distribution", 0.0, 1.0))
        
        # Tính tổng điểm (tối đa 10)
        total_score = sum(score for _, score, _ in scores)
        return round(total_score, 2)
    
    def _calculate_score_breakdown(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Tính điểm chi tiết từng hạng mục"""
        avg_rating = data.get("avg_rating", 0)
        sentiment_pct = data.get("sentiment_percentages", {})
        total_reviews = data.get("total_reviews", 0)
        reviews_with_comments = data.get("reviews_with_comments", 0)
        reviews_with_media = data.get("reviews_with_media", 0)
        rating_dist = data.get("rating_distribution", {})
        
        breakdown = {
            "rating": {
                "score": round((avg_rating / 5.0) * 4.0, 2) if avg_rating else 0.0,
                "max": 4.0,
                "value": avg_rating,
                "label": f"{avg_rating}/5 sao" if avg_rating else "Chưa có đánh giá"
            },
            "sentiment": {
                "score": round((sentiment_pct.get("positive", 0) / 100.0) * 3.0 - (sentiment_pct.get("negative", 0) / 100.0) * 1.5, 2),
                "max": 3.0,
                "value": sentiment_pct,
                "label": f"{sentiment_pct.get('positive', 0)}% tích cực"
            },
            "review_count": {
                "score": round(min(1.0, (total_reviews / 100.0) * 0.5), 2) if total_reviews > 0 else 0.0,
                "max": 1.0,
                "value": total_reviews,
                "label": f"{total_reviews} đánh giá"
            },
            "quality": {
                "score": round(((reviews_with_comments / total_reviews * 0.6) + (reviews_with_media / total_reviews * 0.4)) if total_reviews > 0 else 0.0, 2),
                "max": 1.0,
                "value": {"comments": reviews_with_comments, "media": reviews_with_media},
                "label": f"{reviews_with_comments} có comment, {reviews_with_media} có ảnh"
            }
        }
        
        # Distribution score
        if rating_dist:
            high_ratings = rating_dist.get(4, 0) + rating_dist.get(5, 0)
            low_ratings = rating_dist.get(1, 0) + rating_dist.get(2, 0)
            total_ratings = sum(rating_dist.values())
            if total_ratings > 0:
                high_ratio = high_ratings / total_ratings
                low_ratio = low_ratings / total_ratings
                dist_score = max(0, min(1.0, high_ratio - (low_ratio * 0.5)))
                breakdown["distribution"] = {
                    "score": round(dist_score, 2),
                    "max": 1.0,
                    "value": rating_dist,
                    "label": f"{high_ratings} đánh giá 4-5 sao, {low_ratings} đánh giá 1-2 sao"
                }
        
        return breakdown
    
    def _detailed_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Phân tích chi tiết các khía cạnh"""
        total_reviews = data.get("total_reviews", 0)
        avg_rating = data.get("avg_rating", 0)
        sentiment_pct = data.get("sentiment_percentages", {})
        rating_dist = data.get("rating_distribution", {})
        items = data.get("items", [])
        
        analysis = {
            "strengths": [],
            "weaknesses": [],
            "concerns": [],
            "highlights": []
        }
        
        # Phân tích điểm mạnh
        if avg_rating and avg_rating >= 4.5:
            analysis["strengths"].append(f"Điểm đánh giá rất cao ({avg_rating}/5 sao)")
        
        positive_pct = sentiment_pct.get("positive", 0)
        if positive_pct >= 70:
            analysis["strengths"].append(f"Tỷ lệ đánh giá tích cực cao ({positive_pct}%)")
        
        if total_reviews >= 100:
            analysis["strengths"].append(f"Số lượng đánh giá đáng tin cậy ({total_reviews} reviews)")
        
        # Phân tích điểm yếu
        if avg_rating and avg_rating < 3.5:
            analysis["weaknesses"].append(f"Điểm đánh giá thấp ({avg_rating}/5 sao)")
        
        negative_pct = sentiment_pct.get("negative", 0)
        if negative_pct >= 30:
            analysis["weaknesses"].append(f"Tỷ lệ đánh giá tiêu cực cao ({negative_pct}%)")
        
        # Phân tích mối quan ngại
        if rating_dist:
            one_star = rating_dist.get(1, 0)
            two_star = rating_dist.get(2, 0)
            total_ratings = sum(rating_dist.values())
            if total_ratings > 0:
                low_rating_pct = ((one_star + two_star) / total_ratings) * 100
                if low_rating_pct >= 20:
                    analysis["concerns"].append(f"Tỷ lệ đánh giá 1-2 sao cao ({low_rating_pct:.1f}%)")
        
        # Phân tích highlights từ reviews
        if items:
            # Tìm các từ khóa thường xuất hiện trong reviews tích cực
            positive_keywords = []
            negative_keywords = []
            
            for item in items[:50]:  # Xét 50 reviews đầu
                sentiment_label = item.get("sentiment_label", "").lower()
                text = item.get("text", "").lower()
                rating = item.get("rating", 0)
                
                if "positive" in sentiment_label or rating >= 4:
                    # Extract keywords từ positive reviews
                    words = text.split()[:10]  # Lấy 10 từ đầu
                    positive_keywords.extend(words)
                elif "negative" in sentiment_label or rating <= 2:
                    words = text.split()[:10]
                    negative_keywords.extend(words)
            
            if positive_keywords:
                from collections import Counter
                top_positive = Counter(positive_keywords).most_common(5)
                if top_positive:
                    analysis["highlights"].append({
                        "type": "positive",
                        "keywords": [w for w, _ in top_positive]
                    })
            
            if negative_keywords:
                from collections import Counter
                top_negative = Counter(negative_keywords).most_common(5)
                if top_negative:
                    analysis["highlights"].append({
                        "type": "negative",
                        "keywords": [w for w, _ in top_negative]
                    })
        
        return analysis
    
    def _generate_recommendation(self, overall_score: float, analysis: Dict[str, Any], 
                                product_data: Dict[str, Any]) -> Dict[str, Any]:
        """Tạo khuyến nghị mua hàng"""
        total_reviews = product_data.get("total_reviews", 0)
        confidence = self._calculate_confidence(product_data)
        
        # Xác định mức độ khuyến nghị
        if overall_score >= 8.0 and confidence >= 0.7:
            verdict = "Nên mua"
            level = "high"
            color = "success"
            message = "Sản phẩm có đánh giá tốt và đáng tin cậy. Bạn có thể yên tâm mua hàng."
        elif overall_score >= 6.0 and confidence >= 0.6:
            verdict = "Có thể mua"
            level = "medium"
            color = "warning"
            message = "Sản phẩm có đánh giá khá tốt. Nên xem xét kỹ trước khi quyết định."
        elif overall_score >= 4.0:
            verdict = "Cân nhắc kỹ"
            level = "low"
            color = "warning"
            message = "Sản phẩm có một số điểm cần lưu ý. Nên đọc kỹ reviews trước khi mua."
        else:
            verdict = "Không nên mua"
            level = "very_low"
            color = "danger"
            message = "Sản phẩm có nhiều đánh giá tiêu cực. Không khuyến nghị mua."
        
        # Thêm lý do
        reasons = []
        if analysis.get("strengths"):
            reasons.append(f"Điểm mạnh: {', '.join(analysis['strengths'][:2])}")
        if analysis.get("weaknesses"):
            reasons.append(f"Điểm yếu: {', '.join(analysis['weaknesses'][:2])}")
        if analysis.get("concerns"):
            reasons.append(f"Lưu ý: {', '.join(analysis['concerns'][:2])}")
        
        return {
            "verdict": verdict,
            "level": level,
            "color": color,
            "message": message,
            "reasons": reasons,
            "overall_score": overall_score,
            "confidence": confidence
        }
    
    def _generate_insights(self, product_data: Dict[str, Any], analysis: Dict[str, Any]) -> List[str]:
        """Tạo insights hữu ích cho người dùng"""
        insights = []
        
        total_reviews = product_data.get("total_reviews", 0)
        avg_rating = product_data.get("avg_rating", 0)
        sentiment_pct = product_data.get("sentiment_percentages", {})
        rating_dist = product_data.get("rating_distribution", {})
        
        # Insight về số lượng reviews
        if total_reviews < 10:
            insights.append("⚠️ Số lượng đánh giá còn ít, kết quả có thể chưa đại diện")
        elif total_reviews >= 100:
            insights.append("✅ Số lượng đánh giá đủ lớn, kết quả đáng tin cậy")
        
        # Insight về rating
        if avg_rating:
            if avg_rating >= 4.5:
                insights.append(f"⭐ Điểm đánh giá xuất sắc ({avg_rating}/5 sao)")
            elif avg_rating < 3.0:
                insights.append(f"⚠️ Điểm đánh giá thấp ({avg_rating}/5 sao)")
        
        # Insight về sentiment
        positive_pct = sentiment_pct.get("positive", 0)
        negative_pct = sentiment_pct.get("negative", 0)
        if positive_pct >= 70:
            insights.append(f"😊 {positive_pct}% đánh giá tích cực")
        if negative_pct >= 30:
            insights.append(f"😟 {negative_pct}% đánh giá tiêu cực - cần lưu ý")
        
        # Insight về phân bố rating
        if rating_dist:
            five_star = rating_dist.get(5, 0)
            one_star = rating_dist.get(1, 0)
            total = sum(rating_dist.values())
            if total > 0:
                if five_star / total >= 0.5:
                    insights.append(f"🌟 Hơn 50% khách hàng đánh giá 5 sao")
                if one_star / total >= 0.2:
                    insights.append(f"⚠️ Hơn 20% khách hàng đánh giá 1 sao - cần xem xét kỹ")
        
        return insights
    
    def _calculate_confidence(self, product_data: Dict[str, Any]) -> float:
        """Tính độ tin cậy của đánh giá (0-1)"""
        total_reviews = product_data.get("total_reviews", 0)
        reviews_with_comments = product_data.get("reviews_with_comments", 0)
        
        confidence = 0.0
        
        # Càng nhiều reviews càng tin cậy
        if total_reviews >= 100:
            confidence += 0.4
        elif total_reviews >= 50:
            confidence += 0.3
        elif total_reviews >= 20:
            confidence += 0.2
        elif total_reviews >= 10:
            confidence += 0.1
        
        # Reviews có comment tăng độ tin cậy
        if total_reviews > 0:
            comment_ratio = reviews_with_comments / total_reviews
            confidence += comment_ratio * 0.3
        
        # Có phân bố rating đa dạng
        rating_dist = product_data.get("rating_distribution", {})
        if rating_dist and len([v for v in rating_dist.values() if v > 0]) >= 3:
            confidence += 0.3
        
        return min(1.0, confidence)


# Singleton instance
_recommendation_engine = None

def get_recommendation_engine() -> RecommendationEngine:
    """Get singleton instance"""
    global _recommendation_engine
    if _recommendation_engine is None:
        _recommendation_engine = RecommendationEngine()
    return _recommendation_engine

