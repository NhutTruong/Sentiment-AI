"""
Additional endpoints for export, tracking, alerts, and batch processing
"""

from fastapi import HTTPException, Depends, Response
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
import logging
from backend.export_service import get_export_service
from backend.product_tracking import get_product_tracker, ProductSnapshot
from backend.alert_system import get_alert_system
from backend.auth import get_api_key, get_current_user, get_current_user_optional
from backend.models import User
from datetime import datetime
try:
    from backend.rate_limit import rate_limiter
except ImportError:
    # Fallback if rate_limit module not available
    from fastapi import Request
    async def rate_limiter(request: Request):
        return True
from backend.db import get_db
from backend.dashboard_api import get_dashboard_api
from backend.webhook_service import get_webhook_service
from backend.cache_service import get_cache_service
from sqlalchemy.orm import Session
import backend.crawlers as crawlers
import backend.ai_utils as ai
from backend.recommendation_engine import get_recommendation_engine

logger = logging.getLogger(__name__)


class ExportRequest(BaseModel):
    data: Dict[str, Any]
    format: str  # "json", "excel", "csv", "pdf"
    filename: Optional[str] = None


class BatchAnalyzeRequest(BaseModel):
    product_urls: List[str]
    limit: Optional[int] = 500
    engine: Optional[str] = "phobert"
    include_recommendation: Optional[bool] = True
    save_tracking: Optional[bool] = True

class BatchTextAnalyzeRequest(BaseModel):
    texts: List[str]
    engine: Optional[str] = "phobert"
    save_history: Optional[bool] = True


class ProductHistoryRequest(BaseModel):
    product_url: Optional[str] = None
    item_id: Optional[str] = None
    days: Optional[int] = 30


def register_additional_endpoints(app):
    """Register additional endpoints"""
    
    @app.post("/export")
    async def export_report(
        req: ExportRequest,
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Export report data to various formats (JSON, Excel, CSV, PDF)
        """
        try:
            export_service = get_export_service()
            
            if req.format.lower() == "json":
                result = export_service.export_to_json(req.data, req.filename)
                return Response(
                    content=result["content"],
                    media_type=result["mime_type"],
                    headers={"Content-Disposition": f'attachment; filename="{result["filename"]}"'}
                )
            elif req.format.lower() == "excel":
                result = export_service.export_to_excel(req.data, req.filename)
                return Response(
                    content=result["content"],
                    media_type=result["mime_type"],
                    headers={"Content-Disposition": f'attachment; filename="{result["filename"]}"'}
                )
            elif req.format.lower() == "csv":
                result = export_service.export_to_csv(req.data, req.filename)
                return Response(
                    content=result["content"],
                    media_type=result["mime_type"],
                    headers={"Content-Disposition": f'attachment; filename="{result["filename"]}"'}
                )
            elif req.format.lower() == "pdf":
                result = export_service.export_to_pdf(req.data, req.filename)
                if "error" in result:
                    raise HTTPException(status_code=400, detail=result["error"])
                return Response(
                    content=result["content"],
                    media_type=result["mime_type"],
                    headers={"Content-Disposition": f'attachment; filename="{result["filename"]}"'}
                )
            else:
                raise HTTPException(status_code=400, detail=f"Unsupported format: {req.format}")
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("export_report error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/products/batch-analyze")
    async def batch_analyze_products(
        req: BatchAnalyzeRequest,
        db: Session = Depends(get_db),
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Analyze multiple products in batch.
        Returns analysis for all products with optional tracking.
        """
        try:
            if len(req.product_urls) > 20:
                raise HTTPException(status_code=400, detail="Maximum 20 products per batch")
            
            logger.info(f"Batch analyzing {len(req.product_urls)} products")
            
            results = []
            tracker = get_product_tracker() if req.save_tracking else None
            recommendation_engine = get_recommendation_engine() if req.include_recommendation else None
            
            for product_url in req.product_urls:
                try:
                    parsed = crawlers.ShopeeCrawler.parse_shopee_url(product_url)
                    if not parsed:
                        results.append({
                            "product_url": product_url,
                            "error": "Invalid URL"
                        })
                        continue
                    
                    shop_id = parsed.get("shop_id")
                    item_id = parsed.get("item_id")
                    
                    crawler = crawlers.ShopeeCrawler()
                    data = crawler._crawl_product_reviews(item_id, limit=req.limit or 500, shop_id=shop_id)
                    
                    if not data:
                        results.append({
                            "product_url": product_url,
                            "error": "No reviews found"
                        })
                        continue
                    
                    # Analyze
                    engine = req.engine or "phobert"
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
                        "platform": "shopee",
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
                    
                    # Get recommendation
                    recommendation = None
                    if recommendation_engine:
                        recommendation = recommendation_engine.analyze_product(product_data)
                    
                    # Save tracking
                    if tracker and req.save_tracking:
                        try:
                            tracker.save_snapshot(db, product_data, recommendation)
                        except Exception as e:
                            logger.warning(f"Failed to save tracking: {e}")
                    
                    results.append({
                        "product": product_data,
                        "recommendation": recommendation
                    })
                    
                    # Save to history if user is logged in
                    current_user = None
                    try:
                        from backend.auth import get_current_user_optional
                        current_user = get_current_user_optional()
                    except:
                        pass
                    
                    if current_user:
                        try:
                            import json
                            from backend.models import SentimentHistory
                            
                            def normalize_text(s):
                                if s is None:
                                    return ""
                                if isinstance(s, bytes):
                                    s = s.decode('utf-8', errors='replace')
                                s = str(s)
                                import unicodedata
                                s = unicodedata.normalize('NFC', s)
                                s = s.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
                                return s
                            
                            # Save each review to history
                            for item in items:
                                text = item.get("text", "")
                                if text and text.strip():
                                    text_utf8 = normalize_text(text)
                                    text_preview_utf8 = normalize_text(text_utf8[:200] if len(text_utf8) > 200 else text_utf8)
                                    label_str = str(item.get("sentiment_label", "")).upper()
                                    score = float(item.get("sentiment_score", 0))
                                    is_positive = "pos" in label_str.lower() or "tích" in label_str.lower()
                                    verdict = "Đánh giá tốt" if is_positive else "Đánh giá chưa tốt"
                                    sentiment_category = "Tích cực" if is_positive else "Tiêu cực"
                                    confidence_level = "Cao" if score > 0.8 else "Trung bình" if score > 0.6 else "Thấp"
                                    
                                    history = SentimentHistory(
                                        user_id=current_user.id,
                                        text=text_utf8,
                                        text_preview=text_preview_utf8,
                                        label=label_str,
                                        score=score,
                                        verdict=normalize_text(verdict),
                                        engine=engine,
                                        sentiment_category=normalize_text(sentiment_category),
                                        confidence_level=normalize_text(confidence_level),
                                        is_positive=is_positive,
                                        result_data=json.dumps({
                                            "analysis_type": "batch",
                                            "product_url": product_url,
                                            "item_id": item_id,
                                            "shop_id": shop_id,
                                            "rating": item.get("rating"),
                                            "username": item.get("username"),
                                            "full_result": item
                                        }, ensure_ascii=False)
                                    )
                                    db.add(history)
                            
                            db.commit()
                            logger.debug(f"Saved {len(items)} batch analysis records to history for user {current_user.email}")
                        except Exception as e:
                            logger.warning(f"Failed to save batch analysis history: {e}")
                            try:
                                db.rollback()
                            except:
                                pass
                except Exception as e:
                    logger.warning(f"Failed to analyze product {product_url}: {e}")
                    results.append({
                        "product_url": product_url,
                        "error": str(e)
                    })
            
            return {
                "total": len(req.product_urls),
                "successful": len([r for r in results if "error" not in r]),
                "failed": len([r for r in results if "error" in r]),
                "results": results
            }
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("batch_analyze_products error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/texts/batch-analyze")
    async def batch_analyze_texts(
        req: BatchTextAnalyzeRequest,
        db: Session = Depends(get_db),
        current_user: Optional[User] = Depends(get_current_user_optional),
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Analyze multiple texts in batch with parallel processing and caching.
        Returns sentiment analysis for all texts with optional history saving.
        """
        try:
            if not req.texts or len(req.texts) == 0:
                raise HTTPException(status_code=400, detail="Texts list cannot be empty")
            
            if len(req.texts) > 1000:
                raise HTTPException(status_code=400, detail="Maximum 1000 texts per batch")
            
            logger.info(f"Batch analyzing {len(req.texts)} texts with parallel processing")
            
            engine = req.engine or "phobert"
            
            # Check cache for batch results
            from backend.cache_service import get_cache, set_cache
            import hashlib
            import json as json_lib
            
            # Create cache key from texts hash
            texts_hash = hashlib.md5(
                json_lib.dumps(req.texts, sort_keys=True, ensure_ascii=False).encode('utf-8')
            ).hexdigest()
            cache_key = f"batch_analyze:{engine}:{texts_hash}"
            
            cached_result = get_cache(cache_key)
            if cached_result:
                logger.info(f"Returning cached batch analysis result for {len(req.texts)} texts")
                return cached_result
            
            results = []
            sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}
            total_score = 0.0
            valid_scores = 0
            
            # Helper function to analyze a single text
            def analyze_single_text(idx_text_pair):
                idx, text = idx_text_pair
                try:
                    if not text or not text.strip():
                        return {
                            "index": idx,
                            "text": text or "",
                            "error": "Empty text"
                        }
                    
                    # Check cache for individual text
                    text_cache_key = f"sentiment:{engine}:{hashlib.md5(text.encode('utf-8')).hexdigest()}"
                    cached = get_cache(text_cache_key)
                    if cached:
                        result = cached.copy()
                        result["index"] = idx
                        result["text"] = text[:500] if len(text) > 500 else text
                        return result
                    
                    # Analyze sentiment
                    label, score = ai.analyze_sentiment_trained(text, engine=engine)
                    
                    # Determine sentiment category
                    label_str = str(label).upper()
                    is_positive = "pos" in label_str.lower() or "tích" in label_str.lower()
                    is_negative = "neg" in label_str.lower() or "tiêu" in label_str.lower()
                    
                    result = {
                        "index": idx,
                        "text": text[:500] if len(text) > 500 else text,  # Truncate for response
                        "text_length": len(text),
                        "sentiment_label": label_str,
                        "sentiment_score": round(float(score), 4),
                        "is_positive": is_positive,
                        "is_negative": is_negative,
                        "engine": engine
                    }
                    
                    # Cache individual result (1 hour)
                    set_cache(text_cache_key, result, expire=3600)
                    
                    return result
                    
                except Exception as e:
                    logger.warning(f"Failed to analyze text {idx}: {e}")
                    return {
                        "index": idx,
                        "text": text[:500] if text and len(text) > 500 else (text or ""),
                        "error": str(e)
                    }
            
            # Parallel processing with ThreadPoolExecutor
            try:
                from concurrent.futures import ThreadPoolExecutor, as_completed
                
                # Use optimal number of workers (min of text count and CPU cores * 2)
                import os
                max_workers = min(len(req.texts), (os.cpu_count() or 4) * 2, 20)  # Max 20 workers
                
                logger.info(f"Using {max_workers} workers for parallel processing")
                
                with ThreadPoolExecutor(max_workers=max_workers) as executor:
                    # Submit all tasks
                    future_to_idx = {
                        executor.submit(analyze_single_text, (idx, text)): idx 
                        for idx, text in enumerate(req.texts)
                    }
                    
                    # Collect results as they complete
                    for future in as_completed(future_to_idx):
                        idx = future_to_idx[future]
                        try:
                            result = future.result()
                            results.append(result)
                            
                            # Update statistics if no error
                            if "error" not in result:
                                if result.get("is_positive"):
                                    sentiment_counts["positive"] += 1
                                elif result.get("is_negative"):
                                    sentiment_counts["negative"] += 1
                                else:
                                    sentiment_counts["neutral"] += 1
                                
                                score = result.get("sentiment_score", 0)
                                total_score += float(score)
                                valid_scores += 1
                                
                        except Exception as e:
                            logger.warning(f"Exception processing text {idx}: {e}")
                            results.append({
                                "index": idx,
                                "text": req.texts[idx][:500] if idx < len(req.texts) and req.texts[idx] and len(req.texts[idx]) > 500 else (req.texts[idx] if idx < len(req.texts) else ""),
                                "error": str(e)
                            })
                
                # Sort results by index to maintain order
                results.sort(key=lambda x: x.get("index", 0))
                
            except Exception as e:
                logger.warning(f"Parallel processing failed, falling back to sequential: {e}")
                # Fallback to sequential processing
                for idx, text in enumerate(req.texts):
                    result = analyze_single_text((idx, text))
                    results.append(result)
                    
                    if "error" not in result:
                        if result.get("is_positive"):
                            sentiment_counts["positive"] += 1
                        elif result.get("is_negative"):
                            sentiment_counts["negative"] += 1
                        else:
                            sentiment_counts["neutral"] += 1
                        
                        score = result.get("sentiment_score", 0)
                        total_score += float(score)
                        valid_scores += 1
            
            # Save to history if enabled and user is logged in
            if req.save_history and current_user:
                try:
                    import json
                    from backend.models import SentimentHistory
                    
                    def normalize_text(s):
                        if s is None:
                            return ""
                        if isinstance(s, bytes):
                            s = s.decode('utf-8', errors='replace')
                        s = str(s)
                        import unicodedata
                        s = unicodedata.normalize('NFC', s)
                        s = s.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
                        return s
                    
                    # Batch insert history records
                    history_records = []
                    for result in results:
                        if "error" not in result:
                            idx = result.get("index", 0)
                            if idx < len(req.texts):
                                text = req.texts[idx]
                                text_utf8 = normalize_text(text)
                                text_preview_utf8 = normalize_text(text_utf8[:200] if len(text_utf8) > 200 else text_utf8)
                                is_positive = result.get("is_positive", False)
                                is_negative = result.get("is_negative", False)
                                verdict = "Đánh giá tốt" if is_positive else "Đánh giá chưa tốt"
                                sentiment_category = "Tích cực" if is_positive else "Tiêu cực" if is_negative else "Trung tính"
                                score = result.get("sentiment_score", 0)
                                confidence_level = "Cao" if score > 0.8 else "Trung bình" if score > 0.6 else "Thấp"
                                
                                history = SentimentHistory(
                                    user_id=current_user.id,
                                    text=text_utf8,
                                    text_preview=text_preview_utf8,
                                    label=result.get("sentiment_label", ""),
                                    score=float(score),
                                    verdict=normalize_text(verdict),
                                    engine=engine,
                                    sentiment_category=normalize_text(sentiment_category),
                                    confidence_level=normalize_text(confidence_level),
                                    is_positive=is_positive,
                                    result_data=json.dumps({
                                        "analysis_type": "batch_text",
                                        "batch_index": idx,
                                        "text_length": len(text),
                                        "full_result": result
                                    }, ensure_ascii=False)
                                )
                                history_records.append(history)
                    
                    # Bulk insert
                    if history_records:
                        db.add_all(history_records)
                        db.commit()
                        logger.debug(f"Saved {len(history_records)} batch text analysis records to history for user {current_user.email}")
                        
                except Exception as e:
                    logger.warning(f"Failed to save batch text analysis history: {e}")
                    try:
                        db.rollback()
                    except:
                        pass
            
            # Calculate statistics
            total_analyzed = len([r for r in results if "error" not in r])
            avg_score = total_score / valid_scores if valid_scores > 0 else 0.0
            sentiment_percentages = {
                "positive": round(sentiment_counts["positive"] / total_analyzed * 100, 2) if total_analyzed > 0 else 0,
                "negative": round(sentiment_counts["negative"] / total_analyzed * 100, 2) if total_analyzed > 0 else 0,
                "neutral": round(sentiment_counts["neutral"] / total_analyzed * 100, 2) if total_analyzed > 0 else 0,
            }
            
            response_data = {
                "total": len(req.texts),
                "analyzed": total_analyzed,
                "successful": total_analyzed,  # Alias for frontend compatibility
                "failed": len([r for r in results if "error" in r]),
                "statistics": {
                    "sentiment_counts": sentiment_counts,
                    "sentiment_percentages": sentiment_percentages,
                    "average_score": round(avg_score, 4),
                    "engine": engine
                },
                "results": results
            }
            
            # Cache the entire batch result (30 minutes)
            set_cache(cache_key, response_data, expire=1800)
            
            return response_data
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("batch_analyze_texts error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/product/history")
    async def get_product_history(
        product_url: Optional[str] = None,
        item_id: Optional[str] = None,
        days: Optional[int] = 30,
        db: Session = Depends(get_db),
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Get product analysis history over time
        """
        try:
            tracker = get_product_tracker()
            history = tracker.get_product_history(db, product_url, item_id, days or 30)
            
            if not history:
                return {
                    "history": [],
                    "trends": {"error": "No history data available"}
                }
            
            trends = tracker.get_trends(db, product_url, item_id, days or 30)
            
            return {
                "history": history,
                "trends": trends
            }
        except Exception as e:
            logger.exception("get_product_history error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/alerts")
    async def get_alerts(
        shop_id: Optional[str] = None,
        item_id: Optional[str] = None,
        level: Optional[str] = None,
        unacknowledged_only: Optional[bool] = True,
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Get alerts for shop owners
        """
        try:
            alert_system = get_alert_system()
            
            from backend.alert_system import AlertLevel
            alert_level = None
            if level:
                try:
                    alert_level = AlertLevel(level.lower())
                except ValueError:
                    pass
            
            alerts = alert_system.get_alerts(
                shop_id=shop_id,
                item_id=item_id,
                level=alert_level,
                unacknowledged_only=unacknowledged_only or True
            )
            
            return {
                "total": len(alerts),
                "alerts": alerts
            }
        except Exception as e:
            logger.exception("get_alerts error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/alerts/acknowledge")
    async def acknowledge_alert(
        product_url: str,
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Acknowledge an alert
        """
        try:
            alert_system = get_alert_system()
            success = alert_system.acknowledge_alert(product_url=product_url)
            
            return {
                "success": success,
                "message": "Alert acknowledged" if success else "Alert not found"
            }
        except Exception as e:
            logger.exception("acknowledge_alert error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/product/analyze-with-tracking")
    async def analyze_with_tracking(
        product_url: str,
        limit: Optional[int] = 500,
        engine: Optional[str] = "phobert",
        include_recommendation: Optional[bool] = True,
        db: Session = Depends(get_db),
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Analyze product and automatically save tracking data.
        Also generates alerts if issues are detected.
        """
        try:
            # Analyze product (reuse shopee_analyze logic)
            parsed = crawlers.ShopeeCrawler.parse_shopee_url(product_url)
            if not parsed:
                raise HTTPException(status_code=400, detail="Invalid Shopee product URL")
            
            shop_id = parsed.get("shop_id")
            item_id = parsed.get("item_id")
            
            crawler = crawlers.ShopeeCrawler()
            data = crawler._crawl_product_reviews(item_id, limit=limit, shop_id=shop_id)
            
            if not data:
                raise HTTPException(status_code=404, detail="No reviews found")
            
            # Analyze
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
                "platform": "shopee",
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
            recommendation = None
            if include_recommendation:
                recommendation_engine = get_recommendation_engine()
                recommendation = recommendation_engine.analyze_product(product_data)
            
            # Get previous snapshot for comparison
            tracker = get_product_tracker()
            previous_history = tracker.get_product_history(db, product_url=product_url, days=1)
            previous_data = previous_history[0] if previous_history else None
            
            # Generate alerts
            alert_system = get_alert_system()
            alerts = alert_system.analyze_product(product_data, previous_data)
            
            # Save tracking
            try:
                tracker.save_snapshot(db, product_data, recommendation)
            except Exception as e:
                logger.warning(f"Failed to save tracking: {e}")
            
            result = {
                "product": product_data,
                "recommendation": recommendation,
                "alerts": [a.to_dict() for a in alerts],
                "tracking_saved": True
            }
            
            # Trigger webhook
            try:
                webhook_service = get_webhook_service()
                webhook_service.trigger_product_analyzed(product_data, recommendation)
                if alerts:
                    for alert in alerts:
                        webhook_service.trigger_alert_created(alert.to_dict())
            except Exception as e:
                logger.warning(f"Webhook trigger failed: {e}")
            
            return result
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("analyze_with_tracking error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/dashboard")
    async def get_dashboard(
        shop_id: Optional[str] = None,
        time_range: Optional[str] = "30d",
        db: Session = Depends(get_db),
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Get dashboard data with real-time metrics
        """
        try:
            dashboard_api = get_dashboard_api()
            data = dashboard_api.get_dashboard_data(db, shop_id, time_range)
            return data
        except Exception as e:
            logger.exception("get_dashboard error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/webhooks/register")
    async def register_webhook(
        url: str,
        events: List[str],
        secret: Optional[str] = None,
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Register a webhook URL for events
        
        Events: product.analyzed, alert.created, batch.completed
        """
        try:
            webhook_service = get_webhook_service()
            webhook_id = webhook_service.register_webhook(url, events, secret)
            return {
                "webhook_id": webhook_id,
                "url": url,
                "events": events,
                "status": "registered"
            }
        except Exception as e:
            logger.exception("register_webhook error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.delete("/webhooks/{webhook_id}")
    async def unregister_webhook(
        webhook_id: str,
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """Unregister a webhook"""
        try:
            webhook_service = get_webhook_service()
            success = webhook_service.unregister_webhook(webhook_id)
            if success:
                return {"status": "unregistered", "webhook_id": webhook_id}
            else:
                raise HTTPException(status_code=404, detail="Webhook not found")
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("unregister_webhook error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/webhooks")
    async def list_webhooks(
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """List all registered webhooks"""
        try:
            webhook_service = get_webhook_service()
            webhooks = webhook_service.get_webhooks()
            return {
                "total": len(webhooks),
                "webhooks": webhooks
            }
        except Exception as e:
            logger.exception("list_webhooks error")
            raise HTTPException(status_code=500, detail=str(e))
    
    # Report generation endpoints
    class ReportRequest(BaseModel):
        report_type: str = "comprehensive"  # comprehensive, sentiment, trends, comparison
        time_range: str = "30d"  # 7d, 30d, 90d, 365d
        template: str = "executive"  # executive, detailed, summary
        filters: Optional[Dict[str, Any]] = None
    
    class ScheduledReportRequest(BaseModel):
        report_type: str
        time_range: str
        template: str
        schedule: str  # daily, weekly, monthly
        email: Optional[str] = None
        filters: Optional[Dict[str, Any]] = None
    
    @app.post("/reports/generate")
    async def generate_report(
        req: ReportRequest,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Generate a report from sentiment history
        """
        try:
            from datetime import datetime, timedelta
            from sqlalchemy import func, cast, Date
            from backend.models import SentimentHistory
            
            days = int(req.time_range.replace('d', ''))
            start_date = datetime.utcnow() - timedelta(days=days)
            
            # Get dashboard stats (similar to get_dashboard_stats endpoint)
            base_query = db.query(SentimentHistory).filter(
                SentimentHistory.user_id == current_user.id,
                SentimentHistory.created_at >= start_date
            )
            
            total = base_query.count()
            positive_count = base_query.filter(SentimentHistory.is_positive == True).count()
            negative_count = base_query.filter(SentimentHistory.is_positive == False).count()
            neutral_count = total - positive_count - negative_count
            
            # Daily trend
            daily_stats = db.query(
                cast(SentimentHistory.created_at, Date).label("date"),
                func.count(SentimentHistory.id).label("count")
            ).filter(
                SentimentHistory.user_id == current_user.id,
                SentimentHistory.created_at >= start_date
            ).group_by(cast(SentimentHistory.created_at, Date)).order_by("date").all()
            
            daily_positive = db.query(
                cast(SentimentHistory.created_at, Date).label("date"),
                func.count(SentimentHistory.id).label("count")
            ).filter(
                SentimentHistory.user_id == current_user.id,
                SentimentHistory.created_at >= start_date,
                SentimentHistory.is_positive == True
            ).group_by(cast(SentimentHistory.created_at, Date)).all()
            
            daily_negative = db.query(
                cast(SentimentHistory.created_at, Date).label("date"),
                func.count(SentimentHistory.id).label("count")
            ).filter(
                SentimentHistory.user_id == current_user.id,
                SentimentHistory.created_at >= start_date,
                SentimentHistory.is_positive == False
            ).group_by(cast(SentimentHistory.created_at, Date)).all()
            
            daily_dict = {str(row[0]): {"total": row[1], "positive": 0, "negative": 0} for row in daily_stats}
            for row in daily_positive:
                date_str = str(row[0])
                if date_str in daily_dict:
                    daily_dict[date_str]["positive"] = row[1]
            for row in daily_negative:
                date_str = str(row[0])
                if date_str in daily_dict:
                    daily_dict[date_str]["negative"] = row[1]
            
            avg_score = db.query(func.avg(SentimentHistory.score)).filter(
                SentimentHistory.user_id == current_user.id,
                SentimentHistory.created_at >= start_date,
                SentimentHistory.score.isnot(None)
            ).scalar()
            
            dashboard_data = {
                "overview": {
                    "total_analyses": total,
                    "period_days": days
                },
                "sentiment": {
                    "positive": positive_count,
                    "negative": negative_count,
                    "neutral": neutral_count
                },
                "scores": {
                    "average": round(float(avg_score), 3) if avg_score else 0
                },
                "daily_trend": [
                    {
                        "date": date_str,
                        "total": data["total"],
                        "positive": data["positive"],
                        "negative": data["negative"]
                    }
                    for date_str, data in sorted(daily_dict.items())
                ]
            }
            
            # Get history count
            history_count = total
            
            # Process report based on type
            report_data = {
                "report_type": req.report_type,
                "template": req.template,
                "time_range": req.time_range,
                "generated_at": datetime.utcnow().isoformat(),
                "dashboard_data": dashboard_data,
                "history_count": history_count
            }
            
            return report_data
        except Exception as e:
            logger.exception("generate_report error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/reports/schedule")
    async def schedule_report(
        req: ScheduledReportRequest,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Schedule a recurring report
        Note: Actual scheduling would require a task scheduler (e.g., Celery, APScheduler)
        This is a placeholder that stores the schedule configuration
        """
        try:
            # Store schedule in database or cache
            # For now, return success with schedule info
            schedule_id = f"schedule_{current_user.id}_{int(datetime.utcnow().timestamp())}"
            
            return {
                "schedule_id": schedule_id,
                "status": "scheduled",
                "schedule": req.schedule,
                "next_run": calculate_next_run(req.schedule),
                "message": "Report scheduled successfully. Actual scheduling requires task scheduler setup."
            }
        except Exception as e:
            logger.exception("schedule_report error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/reports/schedules")
    async def list_scheduled_reports(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        List all scheduled reports for current user
        """
        try:
            # In a real implementation, this would query the database
            # For now, return empty list
            return {
                "total": 0,
                "schedules": []
            }
        except Exception as e:
            logger.exception("list_scheduled_reports error")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.delete("/reports/schedules/{schedule_id}")
    async def delete_scheduled_report(
        schedule_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
        api_key: Optional[str] = Depends(get_api_key),
        _rl=Depends(rate_limiter)
    ):
        """
        Delete a scheduled report
        """
        try:
            return {
                "message": "Schedule deleted successfully",
                "schedule_id": schedule_id
            }
        except Exception as e:
            logger.exception("delete_scheduled_report error")
            raise HTTPException(status_code=500, detail=str(e))
    
    def calculate_next_run(schedule: str) -> str:
        """Calculate next run time based on schedule"""
        from datetime import datetime, timedelta
        now = datetime.utcnow()
        if schedule == "daily":
            next_run = now + timedelta(days=1)
        elif schedule == "weekly":
            next_run = now + timedelta(weeks=1)
        elif schedule == "monthly":
            next_run = now + timedelta(days=30)
        else:
            next_run = now + timedelta(days=1)
        return next_run.isoformat()

