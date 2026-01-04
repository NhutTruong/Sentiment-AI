"""
Additional API endpoints for recommendation and shop analytics
These endpoints are imported and included in app_api.py
"""

from fastapi import HTTPException, Depends
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
import logging
import backend.crawlers as crawlers
import backend.ai_utils as ai
from backend.recommendation_engine import get_recommendation_engine
from backend.shop_analytics import get_shop_analytics
from backend.auth import get_api_key
from backend.rate_limit import rate_limiter

logger = logging.getLogger(__name__)


class ProductComparisonRequest(BaseModel):
    product_urls: List[str]
    limit: Optional[int] = 500
    engine: Optional[str] = "phobert"


class ShopReportRequest(BaseModel):
    product_urls: List[str]
    time_range: Optional[str] = "30d"
    engine: Optional[str] = "phobert"


class AggregateRequest(BaseModel):
    sources: List[Dict[str, Any]]
    engine: Optional[str] = "phobert"
    include_recommendation: Optional[bool] = True


def register_recommendation_endpoints(app):
    """Register recommendation endpoints to FastAPI app"""
    
    @app.post("/product/recommendation")
    async def get_product_recommendation(
        product_url: str,
        limit: Optional[int] = 500,
        engine: Optional[str] = "phobert",
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Analyze product and get purchase recommendation.
        Returns detailed recommendation with insights on whether to buy the product.
        """
        try:
            logger.info(f"Getting recommendation for product: {product_url}")
            
            parsed = crawlers.ShopeeCrawler.parse_shopee_url(product_url)
            if not parsed:
                raise HTTPException(status_code=400, detail="Invalid Shopee product URL")
            
            shop_id = parsed.get("shop_id")
            item_id = parsed.get("item_id")
            
            crawler = crawlers.ShopeeCrawler()
            data = crawler._crawl_product_reviews(item_id, limit=limit, shop_id=shop_id)
            
            if not data:
                raise HTTPException(status_code=404, detail="No reviews found for this product")
            
            # Analyze reviews
            pos = neg = neu = 0
            items = []
            rating_distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
            
            for d in data:
                text = d.get("text", "")
                rating = d.get("rating", 0)
                
                if rating in rating_distribution:
                    rating_distribution[rating] += 1
                
                if text.strip():
                    label, score = ai.analyze_sentiment_trained(text, engine=engine)
                else:
                    if rating >= 4:
                        label, score = "POSITIVE", 0.8
                    elif rating <= 2:
                        label, score = "NEGATIVE", 0.8
                    else:
                        label, score = "NEUTRAL", 0.5
                
                l = str(label).lower()
                if "pos" in l or "tích" in l:
                    pos += 1
                elif "neg" in l or "tiêu" in l:
                    neg += 1
                else:
                    neu += 1
                
                items.append({
                    **d,
                    "sentiment_label": label,
                    "sentiment_score": float(score),
                })
            
            ratings_list = [float(i.get("rating", 0)) for i in data if i.get("rating", 0) > 0]
            avg_rating = sum(ratings_list) / len(ratings_list) if ratings_list else None
            
            total_reviews = len(items)
            sentiment_percentages = {
                "positive": round(pos / total_reviews * 100, 2) if total_reviews > 0 else 0,
                "negative": round(neg / total_reviews * 100, 2) if total_reviews > 0 else 0,
                "neutral": round(neu / total_reviews * 100, 2) if total_reviews > 0 else 0,
            }
            
            reviews_with_media = sum(1 for i in items if i.get("has_media", False))
            reviews_with_comments = sum(1 for i in items if i.get("has_comment", False))
            
            product_data = {
                "product_url": product_url,
                "shop_id": shop_id,
                "item_id": item_id,
                "total_reviews": total_reviews,
                "reviews_with_comments": reviews_with_comments,
                "reviews_with_media": reviews_with_media,
                "avg_rating": round(avg_rating, 2) if avg_rating else None,
                "rating_distribution": rating_distribution,
                "sentiment_counts": {
                    "positive": pos,
                    "negative": neg,
                    "neutral": neu
                },
                "sentiment_percentages": sentiment_percentages,
                "engine": engine,
                "items": items,
            }
            
            # Get recommendation
            recommendation_engine = get_recommendation_engine()
            recommendation = recommendation_engine.analyze_product(product_data)
            
            return {
                "product": product_data,
                "recommendation": recommendation
            }
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("get_product_recommendation error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/shop/report")
    async def generate_shop_report(
        req: ShopReportRequest,
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Generate comprehensive report for shop owners.
        Analyzes multiple products and provides insights, issues, and improvement suggestions.
        """
        try:
            logger.info(f"Generating shop report for {len(req.product_urls)} products")
            
            products_data = []
            for product_url in req.product_urls:
                try:
                    parsed = crawlers.ShopeeCrawler.parse_shopee_url(product_url)
                    if not parsed:
                        continue
                    
                    shop_id = parsed.get("shop_id")
                    item_id = parsed.get("item_id")
                    
                    crawler = crawlers.ShopeeCrawler()
                    data = crawler._crawl_product_reviews(item_id, limit=req.limit or 500, shop_id=shop_id)
                    
                    if not data:
                        continue
                    
                    engine = req.engine or "phobert"
                    pos = neg = neu = 0
                    rating_distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
                    
                    for d in data:
                        text = d.get("text", "")
                        rating = d.get("rating", 0)
                        
                        if rating in rating_distribution:
                            rating_distribution[rating] += 1
                        
                        if text.strip():
                            label, _ = ai.analyze_sentiment_trained(text, engine=engine)
                        else:
                            if rating >= 4:
                                label = "POSITIVE"
                            elif rating <= 2:
                                label = "NEGATIVE"
                            else:
                                label = "NEUTRAL"
                        
                        l = str(label).lower()
                        if "pos" in l or "tích" in l:
                            pos += 1
                        elif "neg" in l or "tiêu" in l:
                            neg += 1
                        else:
                            neu += 1
                    
                    ratings_list = [float(i.get("rating", 0)) for i in data if i.get("rating", 0) > 0]
                    avg_rating = sum(ratings_list) / len(ratings_list) if ratings_list else None
                    
                    total_reviews = len(data)
                    sentiment_percentages = {
                        "positive": round(pos / total_reviews * 100, 2) if total_reviews > 0 else 0,
                        "negative": round(neg / total_reviews * 100, 2) if total_reviews > 0 else 0,
                        "neutral": round(neu / total_reviews * 100, 2) if total_reviews > 0 else 0,
                    }
                    
                    reviews_with_media = sum(1 for i in data if i.get("has_media", False))
                    reviews_with_comments = sum(1 for i in data if i.get("has_comment", False))
                    
                    products_data.append({
                        "product_url": product_url,
                        "shop_id": shop_id,
                        "item_id": item_id,
                        "total_reviews": total_reviews,
                        "reviews_with_comments": reviews_with_comments,
                        "reviews_with_media": reviews_with_media,
                        "avg_rating": round(avg_rating, 2) if avg_rating else None,
                        "rating_distribution": rating_distribution,
                        "sentiment_counts": {
                            "positive": pos,
                            "negative": neg,
                            "neutral": neu
                        },
                        "sentiment_percentages": sentiment_percentages,
                    })
                except Exception as e:
                    logger.warning(f"Failed to analyze product {product_url}: {e}")
                    continue
            
            if not products_data:
                raise HTTPException(status_code=404, detail="No products could be analyzed")
            
            shop_analytics = get_shop_analytics()
            report = shop_analytics.generate_shop_report(products_data, req.time_range)
            
            return report
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("generate_shop_report error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/products/compare")
    async def compare_products(
        req: ProductComparisonRequest,
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Compare multiple products side by side.
        Returns comparison analysis with recommendations.
        Uses Redis cache and parallel processing for better performance.
        """
        try:
            if len(req.product_urls) < 2:
                raise HTTPException(status_code=400, detail="Need at least 2 products to compare")
            
            if len(req.product_urls) > 5:
                raise HTTPException(status_code=400, detail="Maximum 5 products can be compared at once")
            
            logger.info(f"Comparing {len(req.product_urls)} products with limit={req.limit}")
            
            # Check cache first
            from backend.cache_service import get_cache_service
            cache = get_cache_service()
            
            # Generate cache key for comparison
            import hashlib
            import json
            cache_key_data = {
                "urls": sorted(req.product_urls),
                "limit": req.limit or 500,
                "engine": req.engine or "phobert"
            }
            cache_key_str = json.dumps(cache_key_data, sort_keys=True)
            cache_key_hash = hashlib.md5(cache_key_str.encode()).hexdigest()
            cache_key = f"product_comparison:{cache_key_hash}"
            
            # Try to get from cache
            cached_result = cache.get(cache_key)
            if cached_result:
                logger.info(f"Returning cached comparison result")
                return cached_result
            
            # Process products in parallel using ThreadPoolExecutor
            from concurrent.futures import ThreadPoolExecutor, as_completed
            
            def analyze_single_product_sync(product_url: str):
                """Analyze a single product (synchronous version for thread pool)"""
                try:
                    # Check individual product cache
                    product_cache_key = f"product_analysis:{product_url}:{req.limit or 500}"
                    cached_product = cache.get(product_cache_key)
                    if cached_product:
                        logger.info(f"Using cached analysis for {product_url[:50]}...")
                        # Need to get recommendation too
                        recommendation_engine = get_recommendation_engine()
                        recommendation = recommendation_engine.analyze_product(cached_product)
                        return {
                            "product": cached_product,
                            "recommendation": recommendation
                        }
                    
                    parsed = crawlers.ShopeeCrawler.parse_shopee_url(product_url)
                    if not parsed:
                        return {"error": "Invalid URL", "product_url": product_url}
                    
                    shop_id = parsed.get("shop_id")
                    item_id = parsed.get("item_id")
                    
                    # Crawl reviews
                    crawler = crawlers.ShopeeCrawler()
                    data = crawler._crawl_product_reviews(item_id, limit=req.limit or 500, shop_id=shop_id)
                    
                    if not data:
                        return {"error": "No reviews found", "product_url": product_url}
                    
                    engine = req.engine or "phobert"
                    pos = neg = neu = 0
                    rating_distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
                    
                    # Analyze sentiment in batch (can be optimized further)
                    for d in data:
                        text = d.get("text", "")
                        rating = d.get("rating", 0)
                        
                        if rating in rating_distribution:
                            rating_distribution[rating] += 1
                        
                        if text.strip():
                            label, _ = ai.analyze_sentiment_trained(text, engine=engine)
                        else:
                            if rating >= 4:
                                label = "POSITIVE"
                            elif rating <= 2:
                                label = "NEGATIVE"
                            else:
                                label = "NEUTRAL"
                        
                        l = str(label).lower()
                        if "pos" in l or "tích" in l:
                            pos += 1
                        elif "neg" in l or "tiêu" in l:
                            neg += 1
                        else:
                            neu += 1
                    
                    ratings_list = [float(i.get("rating", 0)) for i in data if i.get("rating", 0) > 0]
                    avg_rating = sum(ratings_list) / len(ratings_list) if ratings_list else None
                    
                    total_reviews = len(data)
                    sentiment_percentages = {
                        "positive": round(pos / total_reviews * 100, 2) if total_reviews > 0 else 0,
                        "negative": round(neg / total_reviews * 100, 2) if total_reviews > 0 else 0,
                        "neutral": round(neu / total_reviews * 100, 2) if total_reviews > 0 else 0,
                    }
                    
                    reviews_with_media = sum(1 for i in data if i.get("has_media", False))
                    reviews_with_comments = sum(1 for i in data if i.get("has_comment", False))
                    
                    product_data = {
                        "product_url": product_url,
                        "shop_id": shop_id,
                        "item_id": item_id,
                        "total_reviews": total_reviews,
                        "reviews_with_comments": reviews_with_comments,
                        "reviews_with_media": reviews_with_media,
                        "avg_rating": round(avg_rating, 2) if avg_rating else None,
                        "rating_distribution": rating_distribution,
                        "sentiment_counts": {
                            "positive": pos,
                            "negative": neg,
                            "neutral": neu
                        },
                        "sentiment_percentages": sentiment_percentages,
                        "engine": engine,
                    }
                    
                    # Cache individual product analysis (30 minutes)
                    cache.set(product_cache_key, product_data, ttl=1800)
                    
                    recommendation_engine = get_recommendation_engine()
                    recommendation = recommendation_engine.analyze_product(product_data)
                    
                    return {
                        "product": product_data,
                        "recommendation": recommendation
                    }
                except Exception as e:
                    logger.warning(f"Failed to analyze product {product_url}: {e}")
                    return {"error": str(e), "product_url": product_url}
            
            # Process all products in parallel using ThreadPoolExecutor
            products_analysis = []
            max_workers = min(len(req.product_urls), 5)  # Max 5 concurrent crawls
            
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # Submit all tasks
                future_to_url = {
                    executor.submit(analyze_single_product_sync, url): url 
                    for url in req.product_urls
                }
                
                # Collect results as they complete
                for future in as_completed(future_to_url):
                    url = future_to_url[future]
                    try:
                        result = future.result()
                        if "error" not in result:
                            products_analysis.append(result)
                        else:
                            logger.warning(f"Product {url} analysis failed: {result.get('error')}")
                    except Exception as e:
                        logger.error(f"Exception analyzing product {url}: {e}")
            
            # Filter out errors (already done above, but keep for safety)
            products_analysis = [p for p in products_analysis if "error" not in p]
            
            if len(products_analysis) < 2:
                raise HTTPException(status_code=400, detail="Could not analyze enough products for comparison")
            
            # Find best and worst products
            best_product = max(products_analysis, key=lambda x: x["recommendation"].get("overall_score", 0))
            worst_product = min(products_analysis, key=lambda x: x["recommendation"].get("overall_score", 0))
            
            # Calculate comparison statistics
            all_ratings = [p["product"].get("avg_rating", 0) for p in products_analysis if p["product"].get("avg_rating")]
            all_reviews = [p["product"].get("total_reviews", 0) for p in products_analysis]
            all_positive = [p["product"].get("sentiment_percentages", {}).get("positive", 0) for p in products_analysis]
            all_scores = [p["recommendation"].get("overall_score", 0) for p in products_analysis]
            
            comparison_stats = {
                "avg_rating": round(sum(all_ratings) / len(all_ratings), 2) if all_ratings else 0,
                "total_reviews": sum(all_reviews),
                "avg_positive_percent": round(sum(all_positive) / len(all_positive), 2) if all_positive else 0,
                "rating_range": {
                    "min": round(min(all_ratings), 2) if all_ratings else 0,
                    "max": round(max(all_ratings), 2) if all_ratings else 0,
                    "spread": round(max(all_ratings) - min(all_ratings), 2) if all_ratings else 0
                },
                "score_range": {
                    "min": round(min(all_scores), 2) if all_scores else 0,
                    "max": round(max(all_scores), 2) if all_scores else 0,
                    "spread": round(max(all_scores) - min(all_scores), 2) if all_scores else 0
                }
            }
            
            # Add product names if available (extract from URL or use item_id)
            for item in products_analysis:
                product_url = item["product"].get("product_url", "")
                # Try to extract product name from URL or use item_id
                item_id = item["product"].get("item_id", "")
                item["product"]["name"] = product_url.split("/")[-1] if product_url else f"Product {item_id}"
            
            result = {
                "products": products_analysis,
                "comparison": {
                    "best_product": {
                        "url": best_product["product"]["product_url"],
                        "item_id": best_product["product"].get("item_id"),
                        "score": round(best_product["recommendation"].get("overall_score", 0), 2),
                        "rating": best_product["product"].get("avg_rating"),
                        "recommendation": best_product["recommendation"].get("recommendation", {}).get("verdict", "N/A")
                    },
                    "worst_product": {
                        "url": worst_product["product"]["product_url"],
                        "item_id": worst_product["product"].get("item_id"),
                        "score": round(worst_product["recommendation"].get("overall_score", 0), 2),
                        "rating": worst_product["product"].get("avg_rating"),
                        "recommendation": worst_product["recommendation"].get("recommendation", {}).get("verdict", "N/A")
                    },
                    "total_compared": len(products_analysis),
                    "statistics": comparison_stats
                }
            }
            
            # Cache the comparison result (30 minutes)
            cache.set(cache_key, result, ttl=1800)
            logger.info(f"Cached comparison result for {len(req.product_urls)} products")
            
            return result
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("compare_products error")
            raise HTTPException(status_code=500, detail=str(e))

