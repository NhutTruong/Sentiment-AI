from fastapi import FastAPI, HTTPException, Depends, Header, Request
from fastapi.middleware.cors import CORSMiddleware
try:
    from fastapi.middleware.gzip import GZipMiddleware
except ImportError:
    # Fallback for older FastAPI versions
    from starlette.middleware.gzip import GZipMiddleware
from pydantic import BaseModel
from typing import List, Optional, Union, Dict, Any
from pathlib import Path
from contextlib import asynccontextmanager
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import uvicorn
import time
import logging
import os

from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# Import backend-local ai and model utils
import backend.ai_utils as ai
import backend.config as config
import backend.model_utils as model_utils

# Database imports
from backend.db import init_db, get_db
from backend.models import User, Complaint, AnalysisResult, SentimentHistory
from backend.schemas import UserCreate, UserOut, ComplaintCreate, ComplaintOut, AnalysisOut
from sqlalchemy.orm import Session

# RQ / Redis for background jobs
from redis import Redis
from rq import Queue
from backend.redis_service import init_redis, get_redis_client, get_rq_queue, is_redis_available, close_redis
import hashlib

# RAG
import backend.rag as rag
import backend.crawlers as crawlers

# Search
from backend.search_service import SearchService

# Recommendation and Analytics
from backend.recommendation_engine import get_recommendation_engine
from backend.shop_analytics import get_shop_analytics

# Auth router
from backend.auth import router as auth_router, get_current_user, get_current_admin, get_api_key, get_password_hash, get_current_user_optional

# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        # Initialize Redis connection
        redis_connected = init_redis()
        if redis_connected:
            logger.info("Redis initialized and connected")
        else:
            logger.warning("Redis not available - background jobs and caching will be disabled")
        
        if os.environ.get("INIT_DB", "1") == "1":
            init_db()
            logger.info("Database initialized")
        # try to load existing RAG index if present
        try:
            if rag.index_exists():
                result = rag.load_index()
                logger.info(f"✓ RAG index loaded on startup: {result.get('name', 'default')} with {result.get('size', 0)} documents")
            else:
                logger.info("ℹ️ No RAG index found. Create one using POST /rag/index endpoint")
        except Exception as e:
            logger.warning(f"No RAG index loaded on startup: {e}")
        
        # Pre-load embedding model to avoid delay on first chat request
        try:
            rag._preload_embedding_model()
        except Exception as e:
            logger.warning(f"Failed to pre-load RAG embedding model: {e}")
        
        # Pre-load models if configured (optional, can be lazy-loaded)
        # Note: Reply generator model is disabled - focus on PhoBERT
        try:
            if os.environ.get("PRELOAD_MODELS", "false").lower() in ("true", "1", "yes"):
                logger.info("Pre-loading models...")
                # PhoBERT will be loaded on demand when needed
                logger.info("Models ready (PhoBERT will load on demand)")
        except Exception:
            logger.warning("Failed to pre-load models, they will be loaded on demand")

        # create default admin if configured
        admin_email = os.environ.get("ADMIN_EMAIL")
        admin_password = os.environ.get("ADMIN_PASSWORD")
        if admin_email and admin_password:
            from backend.db import SessionLocal
            db = SessionLocal()
            try:
                existing = db.query(User).filter(User.email == admin_email).first()
                if not existing:
                    from backend.auth import get_password_hash
                    hashed = get_password_hash(admin_password)
                    admin = User(email=admin_email, hashed_password=hashed, is_admin=True)
                    db.add(admin)
                    db.commit()
                    logger.info("Created default admin user: %s", admin_email)
                else:
                    # ensure is_admin flag
                    if not getattr(existing, "is_admin", False):
                        existing.is_admin = True
                        db.add(existing)
                        db.commit()
                        logger.info("Granted admin to existing user: %s", admin_email)
            except Exception:
                logger.exception("Failed to create default admin user")
            finally:
                db.close()
    except Exception:
        logger.exception("Failed to initialize database on startup")
    
    yield  # App runs here
    
    # Shutdown
    # Close Redis connection
    try:
        close_redis()
        logger.info("Redis connection closed")
    except Exception as e:
        logger.warning(f"Error closing Redis connection: {e}")

# Middleware to ensure UTF-8 encoding in responses
class UTF8Middleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        # Ensure Content-Type includes charset=utf-8 for JSON/text responses
        content_type = response.headers.get("content-type", "")
        if "application/json" in content_type and "charset" not in content_type:
            response.headers["content-type"] = "application/json; charset=utf-8"
        elif "text/" in content_type and "charset" not in content_type:
            response.headers["content-type"] = content_type + "; charset=utf-8"
        return response

app = FastAPI(
    title="Sentiview AI API",
    lifespan=lifespan,
    description="""
    ## Sentiview AI - Vietnamese Sentiment Analysis Platform
    
    Comprehensive API for analyzing customer sentiment and complaints in Vietnamese text.
    
    ### Features:
    - **Sentiment Analysis**: PhoBERT, BiLSTM, TF-IDF models
    - **Topic Modeling**: BERTopic, TF-IDF + KMeans
    - **Text Processing**: Summarization, keyword extraction, urgency scoring
    - **Advanced AI**: Hate speech detection, sarcasm detection
    - **RAG Chatbot**: Context-aware conversational AI
    - **Multi-platform Crawlers**: Facebook, Shopee, TikTok
    
    ### Authentication:
    - Most endpoints require API key (set via `x-api-key` header)
    - Admin endpoints require JWT authentication
    """,
    version="1.0.0",
    contact={
        "name": "Sentiview AI Support",
        "email": "support@sentiview.ai",
    },
    license_info={
        "name": "MIT",
    },
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# --- Professional Logging Configuration ---
from backend.logging_config import setup_logging, get_logger
import os

# Setup structured logging
use_json_logging = os.environ.get("USE_JSON_LOGGING", "false").lower() in ("true", "1", "yes")
log_file = os.environ.get("LOG_FILE")  # Optional log file path

setup_logging(
    log_level=config.LOG_LEVEL,
    use_json=use_json_logging,
    log_file=log_file
)

logger = get_logger("sentiview_api")

# --- Error Handling ---
from backend.error_handler import register_error_handlers
register_error_handlers(app)

# --- Health Check Endpoints ---
from backend.health import router as health_router
app.include_router(health_router)

# --- Middleware ---
from backend.middleware import (
    CorrelationIDMiddleware,
    RequestLoggingMiddleware,
    SecurityHeadersMiddleware
)
from backend.activity_middleware import ActivityLoggingMiddleware

# Add middleware in order (last added = first executed)
app.add_middleware(GZipMiddleware, minimum_size=1000, compresslevel=6)  # Response compression
app.add_middleware(UTF8Middleware)  # Ensure UTF-8 encoding in responses
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(ActivityLoggingMiddleware)  # Log activities for authenticated users
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(CorrelationIDMiddleware)

# include auth router
app.include_router(auth_router)

# Include notifications endpoints
try:
    from backend.notifications_endpoints import router as notifications_router
    app.include_router(notifications_router)
    logger.info("Notifications endpoints registered")
except Exception as e:
    logger.exception(f"Failed to register notifications endpoints: {e}")
    # Don't fail startup, but log the error

# Include security endpoints
try:
    from backend.security_endpoints import router as security_router
    app.include_router(security_router)
    logger.info("Security endpoints registered")
except Exception as e:
    logger.exception(f"Failed to register security endpoints: {e}")

# Include export templates endpoints
try:
    from backend.export_templates_endpoints import router as export_templates_router
    app.include_router(export_templates_router)
    logger.info("Export templates endpoints registered")
except Exception as e:
    logger.exception(f"Failed to register export templates endpoints: {e}")

# Include activity endpoints
try:
    from backend.activity_endpoints import register_activity_endpoints
    register_activity_endpoints(app)
    logger.info("Activity endpoints registered")
except Exception as e:
    logger.warning(f"Failed to register activity endpoints: {e}")

# Include OAuth2 endpoints
try:
    from backend.oauth2_providers import router as oauth2_router
    app.include_router(oauth2_router)
    logger.info("OAuth2 endpoints registered")
except Exception as e:
    logger.warning(f"Failed to register OAuth2 endpoints: {e}")

# Include analytics endpoints
try:
    from backend.analytics_endpoints import router as analytics_router
    app.include_router(analytics_router)
    logger.info("Analytics endpoints registered")
except Exception as e:
    logger.warning(f"Failed to register analytics endpoints: {e}")

# Include WebSocket endpoints
try:
    from backend.websocket_endpoints import register_websocket_endpoints
    register_websocket_endpoints(app)
    logger.info("WebSocket endpoints registered")
except Exception as e:
    logger.warning(f"Failed to register WebSocket endpoints: {e}")

# Include history endpoints
try:
    from backend.history_endpoints import register_history_endpoints
    register_history_endpoints(app)
    logger.info("History endpoints registered")
except Exception as e:
    logger.warning(f"Failed to register history endpoints: {e}")

# Include recommendation endpoints
try:
    from backend.recommendation_endpoints import register_recommendation_endpoints
    register_recommendation_endpoints(app)
    logger.info("Recommendation endpoints registered")
except Exception as e:
    logger.warning(f"Failed to register recommendation endpoints: {e}")

# Include additional endpoints (export, tracking, alerts, batch, dashboard, webhooks)
try:
    from backend.additional_endpoints import register_additional_endpoints
    register_additional_endpoints(app)
    logger.info("Additional endpoints registered")
except Exception as e:
    logger.warning(f"Failed to register additional endpoints: {e}")

# Include shopping support endpoints
try:
    from backend.shopping_endpoints import router as shopping_router
    app.include_router(shopping_router)
    logger.info("Shopping support endpoints registered")
except Exception as e:
    logger.exception(f"Failed to register shopping support endpoints: {e}")
    # Don't fail startup if shopping endpoints fail to load

# Include shopping tips and knowledge articles endpoints
try:
    from backend.shopping_tips_endpoints import router as shopping_tips_router
    app.include_router(shopping_tips_router)
    logger.info("Shopping tips and knowledge articles endpoints registered")
except Exception as e:
    logger.exception(f"Failed to register shopping tips endpoints: {e}")
    # Don't fail startup if shopping tips endpoints fail to load

# Include gamification endpoints
try:
    from backend.gamification_endpoints import router as gamification_router
    app.include_router(gamification_router)
    logger.info("Gamification endpoints registered")
except Exception as e:
    logger.exception(f"Failed to register gamification endpoints: {e}")
    # Don't fail startup if gamification endpoints fail to load

# Initialize database tables (including ProductSnapshot, ActivityLog, SentimentHistory, Gamification)
try:
    # Import all models to ensure they're registered with Base
    from backend.models import (
        User, Complaint, AnalysisResult, ActivityLog, SentimentHistory,
        Notification, NotificationPreference, UserSession, ApiKey, SecurityEvent,
        ExportTemplate, ScheduledExport
    )
    try:
        from backend.models import ShoppingArticle
    except ImportError:
        pass  # ShoppingArticle is optional
    try:
        from backend.product_tracking import ProductSnapshot
    except ImportError:
        pass  # ProductSnapshot is optional
    try:
        from backend.models_gamification import UserPoints, Achievement, UserAchievement
    except ImportError:
        pass  # Gamification models are optional
    
    from backend.db import init_db
    # This will create all tables if they don't exist
    # In production, use Alembic migrations instead
    try:
        init_db()
        logger.info("Database tables initialized (including ActivityLog and SentimentHistory)")
    except Exception as e:
        logger.warning(f"Database initialization note: {e} (may already exist)")
except Exception as e:
    logger.warning(f"Could not initialize database tables: {e}")

# pwd_context moved to backend.auth - use get_password_hash from there

# Optional Sentry
if getattr(config, "SENTRY_DSN", None):
    try:
        import sentry_sdk

        sentry_sdk.init(dsn=config.SENTRY_DSN, traces_sample_rate=0.1)
        logger.info("Sentry initialized")
    except Exception:
        logger.exception("Failed to initialize Sentry")

# CORS
from fastapi.middleware.cors import CORSMiddleware
allowed = os.environ.get("CORS_ALLOWED_ORIGINS", "*")
if allowed.strip() == "*":
    origins = ["*"]
else:
    origins = [u.strip() for u in allowed.split(",") if u.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus metrics
REQUEST_COUNT = Counter("api_requests_total", "Total API requests", ["endpoint", "method", "status"])
REQUEST_LATENCY = Histogram("request_latency_seconds", "Request latency", ["endpoint"])

# Import rate_limiter from centralized module to avoid duplication
from backend.rate_limit import rate_limiter


# get_api_key moved to backend.auth for consistency - imported above


# Middleware to collect metrics
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.time()
    try:
        response = await call_next(request)
    except Exception as e:
        # record exception as 500
        REQUEST_COUNT.labels(request.url.path, request.method, "500").inc()
        REQUEST_LATENCY.labels(request.url.path).observe(time.time() - start)
        # Use exception() method which automatically captures traceback
        try:
            logger.exception(f"Unhandled exception in request: {e}")
        except AttributeError:
            # Fallback if exception() method not available
            logger.error(f"Unhandled exception in request: {e}", exc_info=e)
        raise
    resp_time = time.time() - start
    REQUEST_COUNT.labels(request.url.path, request.method, str(response.status_code)).inc()
    REQUEST_LATENCY.labels(request.url.path).observe(resp_time)
    return response


# ---- Prometheus endpoint ----
@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


# ---- Request/response models ----
class TextRequest(BaseModel):
    text: str
    use_lightweight: Optional[bool] = True
    max_len: Optional[int] = None
    engine: Optional[str] = None  # 'phobert' | 'bilstm' to use trained checkpoints


class SummarizeRequest(BaseModel):
    text: Union[str, List[str]]
    max_len: Optional[int] = 50


class ReplyRequest(BaseModel):
    text: str
    max_len: Optional[int] = 100


class KeywordsRequest(BaseModel):
    texts: Union[str, List[str]]
    top_n: Optional[int] = 10


class TopicRequest(BaseModel):
    texts: Union[str, List[str]]
    n_topics: Optional[int] = 8
    top_n_terms: Optional[int] = 8


class AdvancedAnalysisRequest(BaseModel):
    texts: List[str]
    include_sentiment: Optional[bool] = True
    include_topics: Optional[bool] = False  # Default OFF for performance
    include_keywords: Optional[bool] = False  # Default OFF for performance
    include_urgency: Optional[bool] = False  # Default OFF for performance
    include_hatespeech: Optional[bool] = False  # Default OFF for performance
    include_sarcasm: Optional[bool] = False  # Default OFF for performance
    include_summary: Optional[bool] = False  # Default OFF for performance
    n_topics: Optional[int] = 5  # Reduced from 8
    top_n_keywords: Optional[int] = 5  # Reduced from 10
    use_advanced_models: Optional[bool] = False  # Default OFF for performance


class UrgencyRequest(BaseModel):
    text: str


# RAG endpoints
class RagIndexRequest(BaseModel):
    source: Optional[str] = "db"  # or "list"
    docs: Optional[List[Dict[str, str]]] = None
    name: Optional[str] = "default"
    enqueue: Optional[bool] = False


class RagSearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5
    name: Optional[str] = "default"


class RagChatRequest(BaseModel):
    query: str
    top_k: Optional[int] = 3
    max_len: Optional[int] = 200
    name: Optional[str] = "default"
    conversation_history: Optional[List[Dict[str, str]]] = None


@app.post("/rag/index")
def rag_index(req: RagIndexRequest, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)):
    try:
        name = req.name or "default"
        if req.source == "db":
            # fetch complaints
            rows = db.query(Complaint).all()
            docs = [r.text for r in rows]
            ids = [str(r.id) for r in rows]
        elif req.source == "list" and req.docs:
            ids = [d.get("id", str(i)) for i, d in enumerate(req.docs)]
            docs = [d.get("text", "") for d in req.docs]
        else:
            raise HTTPException(status_code=400, detail="Invalid source or docs")

        if req.enqueue:
            # enqueue background job to build index
            q = get_rq_queue()
            if not q:
                raise HTTPException(status_code=503, detail="Redis not available. Cannot enqueue job.")
            job = q.enqueue("backend.worker.build_rag_index", docs, ids, name)
            
            # Store job status in cache
            from backend.cache_service import get_cache_service
            cache = get_cache_service()
            cache.set_job_status(job.get_id(), {
                "status": "queued",
                "name": name,
                "doc_count": len(docs),
                "created_at": time.time()
            })
            
            return {"job_id": job.get_id(), "status": "queued"}

        res = rag.build_index_from_list(docs, ids=ids, name=name, overwrite=True)
        return res
    except Exception as e:
        logger.exception("rag index error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/rag/search")
def rag_search(req: RagSearchRequest):
    try:
        # Check cache first
        from backend.cache_service import get_cache_service
        cache = get_cache_service()
        top_k = req.top_k or 5
        cached_results = cache.get_cached_rag_search(req.query, top_k)
        if cached_results is not None:
            logger.debug(f"Returning cached RAG search results for query: {req.query[:50]}...")
            return {"results": cached_results}
        
        results = rag.search_index(req.query, top_k=top_k, name=req.name or "default")
        
        # Cache the results (30 minutes TTL)
        cache.cache_rag_search(req.query, top_k, results, ttl=1800)
        
        return {"results": results}
    except Exception as e:
        logger.exception("rag search error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/rag/chat")
async def rag_chat(
    req: RagChatRequest,
    api_key: Optional[str] = Depends(get_api_key),
    current_user: Optional[User] = Depends(get_current_user_optional),
    _rl=Depends(rate_limiter)
):
    """
    Chatbot endpoint với hỗ trợ nhiều API providers:
    - OpenAI GPT (set OPENAI_API_KEY)
    - Hugging Face (set HUGGINGFACE_API_KEY)
    - Google Gemini (set GEMINI_API_KEY)
    - Fallback to local models
    
    Conversation history có thể được gửi để chatbot nhớ context.
    Results are cached in Redis for better performance.
    """
    try:
        # Validate input
        if not req.query or not req.query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        # Check cache first (only for simple queries without history)
        from backend.cache_service import get_cache_service
        cache = get_cache_service()
        cache_key = None
        if not req.conversation_history or len(req.conversation_history) == 0:
            cache_key = f"chatbot:{hashlib.md5(req.query.encode()).hexdigest()}"
            cached_result = cache.get(cache_key) if cache_key else None
            if cached_result:
                logger.debug(f"Returning cached chatbot response for query: {req.query[:50]}...")
                return cached_result
        
        from backend.chatbot_service import get_chatbot_response
        
        # Try to get RAG sources first to enhance context
        rag_context = ""
        sources = []
        try:
            rag_results = rag.search_index(req.query, top_k=req.top_k or 3, name=req.name or "default")
            if rag_results and isinstance(rag_results, list) and len(rag_results) > 0:
                sources = rag_results
                # Build context from RAG results
                rag_context = "\n\nThông tin liên quan từ hệ thống:\n"
                for i, result in enumerate(rag_results[:3], 1):
                    if isinstance(result, dict):
                        text = result.get("text", result.get("content", ""))
                        if text:
                            rag_context += f"{i}. {text[:200]}...\n"
                    elif isinstance(result, str):
                        rag_context += f"{i}. {result[:200]}...\n"
        except Exception as e:
            logger.debug(f"RAG search failed (non-critical): {e}")
            # Continue without RAG context
        
        # Get response from chatbot service with conversation history and RAG context
        try:
            # Pass RAG context separately instead of embedding in query
            answer = get_chatbot_response(req.query, req.conversation_history, rag_context=rag_context)
            
            # Ensure answer is not empty
            if not answer or not answer.strip():
                answer = "Xin lỗi, tôi không thể tạo phản hồi cho câu hỏi này. Vui lòng thử lại với câu hỏi khác."
        except Exception as e:
            logger.exception("Chatbot service error")
            answer = f"Xin lỗi, đã có lỗi xảy ra khi xử lý câu hỏi của bạn: {str(e)}. Vui lòng thử lại sau."
        
        result = {
            "answer": answer,
            "sources": sources,
            "query": req.query,
            "has_rag_context": len(sources) > 0
        }
        
        # Cache the result (5 minutes TTL for simple queries)
        if cache_key and cache.enabled:
            cache.set(cache_key, result, ttl=300)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("rag chat error")
        # Final fallback
        try:
            from backend.chatbot_service import get_chatbot_response
            answer = get_chatbot_response(req.query, req.conversation_history or [])
            return {
                "answer": answer or "Xin lỗi, tôi không thể trả lời câu hỏi này.",
                "sources": [],
                "query": req.query,
                "has_rag_context": False
            }
        except Exception as fallback_error:
            logger.exception("Fallback chatbot error")
            raise HTTPException(
                status_code=500, 
                detail=f"Chatbot service unavailable: {str(fallback_error)}"
            )


# DB-backed endpoints: Users and Complaints
# Note: Startup logic moved to lifespan handler above


@app.post("/users", response_model=UserOut)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # check existing
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")
    hashed = get_password_hash(user.password)
    db_user = User(email=user.email, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.get("/users", response_model=List[UserOut])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)):
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@app.post("/complaints")
def create_complaint(req: ComplaintCreate, db: Session = Depends(get_db)):
    # store complaint
    c = Complaint(user_id=req.user_id, text=req.text)
    db.add(c)
    db.commit()
    db.refresh(c)

    # run analysis using trained PhoBERT model
    sentiment_label, sentiment_score = ai.analyze_sentiment_trained(req.text, engine="phobert")
    summary = ai.summarize_text_cached(req.text)
    keywords = ", ".join(ai.extract_keywords_cached(req.text, top_n=6))
    urg = ai.score_urgency(req.text)

    analysis = AnalysisResult(
        complaint_id=c.id,
        sentiment_label=sentiment_label,
        sentiment_score=sentiment_score,
        summary=summary,
        keywords=keywords,
        urgency_score=urg.get("score"),
        urgency_routing=urg.get("routing"),
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    return {"complaint_id": c.id, "analysis_id": analysis.id}


@app.post("/complaints/{complaint_id}/enqueue")
def enqueue_complaint_analysis(complaint_id: int):
    """Enqueue background analysis for a complaint using RQ."""
    try:
        q = get_rq_queue()
        if not q:
            raise HTTPException(status_code=503, detail="Redis not available. Cannot enqueue job.")
        job = q.enqueue("backend.worker.process_complaint", complaint_id)
        
        # Store job status in cache
        from backend.cache_service import get_cache_service
        cache = get_cache_service()
        cache.set_job_status(job.get_id(), {
            "status": "queued",
            "complaint_id": complaint_id,
            "created_at": time.time()
        })
        
        return {"job_id": job.get_id(), "status": "queued"}
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("enqueue failed")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/complaints/{complaint_id}")
def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")
    analysis = db.query(AnalysisResult).filter(AnalysisResult.complaint_id == complaint_id).first()
    return {"complaint": c, "analysis": analysis}


# List complaints with nested analysis (for dashboard)
@app.get("/complaints")
def list_complaints(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    try:
        q = (
            db.query(Complaint, AnalysisResult)
            .outerjoin(AnalysisResult, AnalysisResult.complaint_id == Complaint.id)
            .order_by(Complaint.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        rows = q.all()
        results = []
        for c, a in rows:
            item = {
                "id": c.id,
                "user_id": c.user_id,
                "text": c.text,
                "processed_text": c.processed_text,
                "created_at": c.created_at,
                "analysis": None,
            }
            if a:
                item["analysis"] = {
                    "id": a.id,
                    "complaint_id": a.complaint_id,
                    "sentiment_label": a.sentiment_label,
                    "sentiment_score": a.sentiment_score,
                    "summary": a.summary,
                    "keywords": a.keywords,
                    "urgency_score": a.urgency_score,
                    "urgency_routing": a.urgency_routing,
                    "created_at": a.created_at,
                }
            results.append(item)
        return results
    except Exception as e:
        logger.exception("list_complaints error")
        raise HTTPException(status_code=500, detail=str(e))


# ---- Platform analysis (Shopee/TikTok) ----
class PlatformAnalyzeRequest(BaseModel):
    platform: str  # 'shopee' | 'tiktok' | 'facebook'
    query: Optional[str] = None
    product_id: Optional[str] = None  # for shopee
    product_url: Optional[str] = None  # full Shopee product URL
    shop_id: Optional[str] = None     # for shopee
    video_id: Optional[str] = None    # for tiktok
    limit: Optional[int] = 100
    engine: Optional[str] = None      # 'phobert' | 'bilstm' to use trained model


# ---- Shopee Product Analysis ----
class ShopeeAnalyzeRequest(BaseModel):
    product_url: str  # Full Shopee product URL
    limit: Optional[int] = 500  # Max number of reviews to analyze
    engine: Optional[str] = "phobert"  # Use trained PhoBERT model
    include_recommendation: Optional[bool] = True  # Include purchase recommendation


class ProductComparisonRequest(BaseModel):
    product_urls: List[str]  # List of product URLs to compare
    limit: Optional[int] = 500
    engine: Optional[str] = "phobert"


class ShopReportRequest(BaseModel):
    product_urls: List[str]  # List of shop product URLs
    time_range: Optional[str] = "30d"  # "7d", "30d", "90d", "all"
    engine: Optional[str] = "phobert"


class AggregateRequest(BaseModel):
    sources: List[Dict[str, Any]]  # List of sources: [{"platform": "shopee", "url": "...", "limit": 500}]
    engine: Optional[str] = "phobert"
    include_recommendation: Optional[bool] = True


@app.post("/shopee/analyze")
async def shopee_analyze(
    req: ShopeeAnalyzeRequest, 
    api_key: Optional[str] = Depends(get_api_key),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
    _rl=Depends(rate_limiter)
):
    """
    Analyze Shopee product reviews from product URL.
    Crawls all reviews, ratings, and images, then analyzes sentiment using trained PhoBERT model.
    Results are cached in Redis for 30 minutes.
    """
    try:
        # Check cache first
        from backend.cache_service import get_cache_service
        cache = get_cache_service()
        cached_result = cache.get_cached_product_analysis(req.product_url)
        if cached_result:
            logger.info(f"Returning cached Shopee analysis for: {req.product_url[:80]}...")
            return cached_result
        
        logger.info(f"Analyzing Shopee product: {req.product_url[:80]}...")
        
        # Parse URL and crawl reviews
        parsed = crawlers.ShopeeCrawler.parse_shopee_url(req.product_url)
        if not parsed:
            raise HTTPException(status_code=400, detail="Invalid Shopee product URL")
        
        shop_id = parsed.get("shop_id")
        item_id = parsed.get("item_id")
        
        # Crawl all reviews
        crawler = crawlers.ShopeeCrawler()
        data = crawler._crawl_product_reviews(item_id, limit=req.limit or 500, shop_id=shop_id)
        
        if not data:
            raise HTTPException(status_code=404, detail="No reviews found for this product")
        
        # Analyze each review with trained PhoBERT model (silently, no per-review logging)
        engine = req.engine or "phobert"
        logger.info(f"Analyzing {len(data)} reviews with {engine} (silent mode - no per-review logs)...")
        
        pos = neg = neu = 0
        items = []
        rating_distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        sentiment_by_rating = {"positive": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
                              "negative": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
                              "neutral": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}}
        
        for d in data:
            text = d.get("text", "")
            rating = d.get("rating", 0)
            
            # Count rating distribution
            if rating in rating_distribution:
                rating_distribution[rating] += 1
            
            # Analyze sentiment using trained PhoBERT
            if text.strip():
                label, score = ai.analyze_sentiment_trained(text, engine=engine)
            else:
                # If no comment, infer sentiment from rating
                if rating >= 4:
                    label, score = "POSITIVE", 0.8
                elif rating <= 2:
                    label, score = "NEGATIVE", 0.8
                else:
                    label, score = "NEUTRAL", 0.5
            
            l = str(label).lower()
            if "pos" in l or "tích" in l:
                pos += 1
                if rating in sentiment_by_rating["positive"]:
                    sentiment_by_rating["positive"][rating] += 1
            elif "neg" in l or "tiêu" in l:
                neg += 1
                if rating in sentiment_by_rating["negative"]:
                    sentiment_by_rating["negative"][rating] += 1
            else:
                neu += 1
                if rating in sentiment_by_rating["neutral"]:
                    sentiment_by_rating["neutral"][rating] += 1
            
            items.append({
                **d,
                "sentiment_label": label,
                "sentiment_score": float(score),
            })
        
        # Calculate statistics
        logger.info(f"✓ Analysis complete: {pos} positive, {neg} negative, {neu} neutral")
        ratings_list = [float(i.get("rating", 0)) for i in data if i.get("rating", 0) > 0]
        avg_rating = sum(ratings_list) / len(ratings_list) if ratings_list else None
        
        # Calculate sentiment percentages
        total_reviews = len(items)
        sentiment_percentages = {
            "positive": round(pos / total_reviews * 100, 2) if total_reviews > 0 else 0,
            "negative": round(neg / total_reviews * 100, 2) if total_reviews > 0 else 0,
            "neutral": round(neu / total_reviews * 100, 2) if total_reviews > 0 else 0,
        }
        
        # Get reviews with media
        reviews_with_media = sum(1 for i in items if i.get("has_media", False))
        reviews_with_images = sum(1 for i in items if i.get("has_images", False))
        reviews_with_videos = sum(1 for i in items if i.get("has_videos", False))
        reviews_with_comments = sum(1 for i in items if i.get("has_comment", False))
        
        # Count total media
        total_images = sum(len(i.get("image_urls", [])) for i in items)
        total_videos = sum(len(i.get("video_urls", [])) for i in items)
        
        result = {
            "product_url": req.product_url,
            "shop_id": shop_id,
            "item_id": item_id,
            "total_reviews": total_reviews,
            "reviews_with_comments": reviews_with_comments,
            "reviews_with_media": reviews_with_media,
            "reviews_with_images": reviews_with_images,
            "reviews_with_videos": reviews_with_videos,
            "total_images": total_images,
            "total_videos": total_videos,
            "avg_rating": round(avg_rating, 2) if avg_rating else None,
            "rating_distribution": rating_distribution,
            "sentiment_counts": {
                "positive": pos,
                "negative": neg,
                "neutral": neu
            },
            "sentiment_percentages": sentiment_percentages,
            "sentiment_by_rating": sentiment_by_rating,
            "engine": engine,
            "items": items,
        }
        
        # Cache the result (30 minutes TTL)
        cache.cache_product_analysis(req.product_url, result, ttl=1800)
        
        # Save to history if user is logged in
        if current_user:
            try:
                import json
                from backend.models import SentimentHistory
                
                # Helper function for text normalization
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
                                "analysis_type": "shopee",
                                "product_url": req.product_url,
                                "item_id": item_id,
                                "shop_id": shop_id,
                                "rating": item.get("rating"),
                                "username": item.get("username"),
                                "full_result": item
                            }, ensure_ascii=False)
                        )
                        db.add(history)
                
                db.commit()
                logger.debug(f"Saved {len(items)} Shopee analysis records to history for user {current_user.email}")
            except Exception as e:
                logger.warning(f"Failed to save Shopee analysis history: {e}")
                try:
                    db.rollback()
                except:
                    pass
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("shopee_analyze error")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/shopee/{item_id}/comments")
async def get_shopee_comments(
    item_id: str,
    shop_id: Optional[str] = None,
    limit: Optional[int] = 1000,
    api_key: Optional[str] = Depends(get_api_key),
    _rl=Depends(rate_limiter)
):
    """
    Get all comments for a Shopee product with complaint detection using PhoBERT.
    """
    try:
        crawler = crawlers.ShopeeCrawler()
        
        # If shop_id not provided, try to get it from product detail
        if not shop_id:
            try:
                product_url = f"https://shopee.vn/api/v2/item/get_detail"
                prod_params = {"itemid": item_id}
                prod_resp = crawler.session.get(product_url, params=prod_params, timeout=30)
                if prod_resp.status_code == 200:
                    prod_data = prod_resp.json()
                    shop_id = str(prod_data.get("data", {}).get("shopid", ""))
            except Exception:
                logger.warning("Could not fetch shop_id automatically")
        
        data = crawler._crawl_product_reviews(item_id, limit=limit or 1000, shop_id=shop_id)
        
        if not data:
            raise HTTPException(status_code=404, detail="No reviews found for this product")
        
        # Filter only reviews with comments
        comments = [d for d in data if d.get("has_comment", False) and d.get("text", "").strip()]
        
        # Analyze each comment for complaint detection using PhoBERT
        results = []
        for comment_data in comments:
            text = comment_data.get("text", "")
            if not text.strip():
                continue
            
            # Use PhoBERT to detect if it's a complaint (negative sentiment indicates complaint)
            label, score = ai.analyze_sentiment_trained(text, engine="phobert")
            is_complaint = "neg" in str(label).lower() or "tiêu" in str(label).lower()
            
            results.append({
                "id": comment_data.get("id"),
                "username": comment_data.get("username", "Anonymous"),
                "text": text,
                "rating": comment_data.get("rating", 0),
                "created_time": comment_data.get("created_time"),
                "is_complaint": is_complaint,
                "sentiment_label": label,
                "sentiment_score": float(score),
            })
        
        return {
            "item_id": item_id,
            "shop_id": shop_id or data[0].get("shop_id") if data else None,
            "total_comments": len(results),
            "comments": results,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("get_shopee_comments error")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/shopee/{item_id}/images")
async def get_shopee_images(
    item_id: str,
    shop_id: Optional[str] = None,
    limit: Optional[int] = 1000,
    api_key: Optional[str] = Depends(get_api_key),
    _rl=Depends(rate_limiter)
):
    """
    Get all images from Shopee product reviews.
    """
    try:
        crawler = crawlers.ShopeeCrawler()
        
        # If shop_id not provided, try to get it from product detail
        if not shop_id:
            try:
                product_url = f"https://shopee.vn/api/v2/item/get_detail"
                prod_params = {"itemid": item_id}
                prod_resp = crawler.session.get(product_url, params=prod_params, timeout=30)
                if prod_resp.status_code == 200:
                    prod_data = prod_resp.json()
                    shop_id = str(prod_data.get("data", {}).get("shopid", ""))
            except Exception:
                logger.warning("Could not fetch shop_id automatically")
        
        data = crawler._crawl_product_reviews(item_id, limit=limit or 1000, shop_id=shop_id)
        
        if not data:
            raise HTTPException(status_code=404, detail="No reviews found for this product")
        
        # Collect all images from all reviews
        all_images = []
        for review_data in data:
            media_urls = review_data.get("media_urls", [])
            if media_urls:
                for img_url in media_urls:
                    all_images.append({
                        "url": img_url,
                        "review_id": review_data.get("id"),
                        "username": review_data.get("username", "Anonymous"),
                        "rating": review_data.get("rating", 0),
                        "comment": review_data.get("text", ""),
                        "created_time": review_data.get("created_time"),
                    })
        
        return {
            "item_id": item_id,
            "shop_id": shop_id or data[0].get("shop_id") if data else None,
            "total_images": len(all_images),
            "images": all_images,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("get_shopee_images error")
        raise HTTPException(status_code=500, detail=str(e))


# Note: Shopee Seller API endpoints removed - not needed for crawling product reviews
# Use public API endpoints: /shopee/analyze, /shopee/{item_id}/comments, /shopee/{item_id}/images


@app.post("/platform/analyze")
def platform_analyze(req: PlatformAnalyzeRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    try:
        platform = (req.platform or "").lower()
        params = {}
        if platform == "shopee":
            if req.product_url:
                params["product_url"] = req.product_url
            else:
                params["product_id"] = req.product_id or req.query
                params["shop_id"] = req.shop_id
        elif platform == "tiktok":
            params["video_id"] = req.video_id or req.query
        query = req.query or req.product_id or req.video_id or ""
        data = crawlers.crawl_platform(platform, query=query, limit=req.limit or 100, **params)

        pos = neg = neu = 0
        items = []
        for d in data:
            text = d.get("text") or ""
            if not text.strip():
                continue
            # Use trained PhoBERT model by default
            engine = req.engine or "phobert"
            if engine in ("phobert", "bilstm"):
                label, score = ai.analyze_sentiment_trained(text, engine=engine)
            else:
                label, score = ai.analyze_sentiment_trained(text, engine="phobert")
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
                "sentiment_score": score,
                "media_urls": d.get("media_urls", []),
            })

        # Aggregate rating if available
        ratings = [float(i.get("rating", 0)) for i in data if i.get("rating") is not None]
        avg_rating = sum(ratings) / len(ratings) if ratings else None

        return {
            "platform": platform,
            "query": query,
            "counts": {"positive": pos, "negative": neg, "neutral": neu},
            "avg_rating": avg_rating,
            "total": len(items),
            "items": items[: min(len(items), req.limit or 100)],
        }
    except Exception as e:
        logger.exception("platform_analyze error")
        raise HTTPException(status_code=500, detail=str(e))


# existing endpoints (sentiment, summarize, reply, keywords, topics, urgency)
@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/status")
async def status():
    found, missing = model_utils.check_models_exist()
    # Check PhoBERT model status
    phobert_loaded = ai._phobert_trained is not None and ai._phobert_tok is not None
    phobert_path = model_utils.PHOBERT_CKPT
    phobert_exists = Path(phobert_path).exists()
    
    # also check whether heavy models are loaded (deprecated, kept for compatibility)
    loaded = {
        "summarizer_loaded": ai._summarizer is not None,
        "sentiment_loaded": ai._sentiment is not None,  # deprecated
        "reply_loaded": False,  # Reply generator model is disabled
        "phobert_loaded": phobert_loaded,  # Main model
        "phobert_path": phobert_path,
        "phobert_exists": phobert_exists,
        "active_model": model_utils.ACTIVE_MODEL,
    }
    
    # Check Redis status
    redis_status = {
        "available": is_redis_available(),
        "url": os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    }
    
    return {
        "found": found, 
        "missing": missing, 
        "loaded": loaded,
        "redis": redis_status
    }


@app.post("/sentiment/debug")
async def sentiment_debug(req: TextRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    """
    Debug endpoint để kiểm tra model prediction chi tiết.
    Dùng để verify model predict gì và mapping có đúng không.
    """
    try:
        engine = req.engine or "phobert"
        engine = engine.lower()
        
        # Use the same function but return debug info
        label, score = ai.analyze_sentiment_trained(req.text, engine=engine)
        
        # Determine is_positive
        label_str = str(label).upper().strip()
        is_positive = label_str == "POSITIVE"
        
        return {
            "text_preview": req.text[:100],
            "engine": engine,
            "raw_label": label,
            "label_str": label_str,
            "is_positive": is_positive,
            "score": float(score),
            "verdict": "Đánh giá tốt" if is_positive else "Đánh giá chưa tốt",
            "note": "Training: label 0=POSITIVE (tốt), label 1=NEGATIVE (chưa tốt)"
        }
    except Exception as e:
        logger.exception("sentiment_debug error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/sentiment")
async def sentiment(
    req: TextRequest, 
    current_user: Optional[User] = Depends(get_current_user_optional),
    api_key: Optional[str] = Depends(get_api_key), 
    _rl=Depends(rate_limiter),
    db: Session = Depends(get_db)
):
    try:
        # Use trained models: phobert, bilstm, or sklearn_clf
        engine = req.engine or "phobert"
        engine = engine.lower()
        
        # Check cache first
        from backend.cache_service import get_cache_service
        cache = get_cache_service()
        cached_result = cache.get_cached_sentiment(req.text, engine)
        if cached_result:
            logger.debug(f"Returning cached sentiment result for text: {req.text[:50]}...")
            # Still save to history if user is logged in
            if current_user:
                try:
                    from backend.models import SentimentHistory
                    import json
                    history = SentimentHistory(
                        user_id=current_user.id,
                        text=req.text[:200] if len(req.text) <= 200 else req.text,
                        text_preview=req.text[:200] if len(req.text) > 200 else req.text,
                        label=cached_result.get("label", ""),
                        score=float(cached_result.get("score", 0)),
                        verdict=cached_result.get("verdict", ""),
                        engine=engine,
                        sentiment_category=cached_result.get("sentiment_category", ""),
                        confidence_level=cached_result.get("confidence_level", ""),
                        is_positive=cached_result.get("is_positive", False),
                        result_data=json.dumps(cached_result, ensure_ascii=False)
                    )
                    db.add(history)
                    db.commit()
                except Exception as e:
                    logger.warning(f"Failed to save cached sentiment to history: {e}")
                    db.rollback()
            return cached_result
        
        # Support all trained models
        if engine in ("phobert", "bilstm", "sklearn_clf", "sklearn"):
            label, score = ai.analyze_sentiment_trained(req.text, engine=engine)
            # Note: analyze_sentiment_trained will automatically fallback to phobert if bilstm is not available
        elif engine in ("tfidf", "lightweight"):
            # Legacy lightweight mode
            label, score = ai.analyze_sentiment(req.text, use_lightweight=True)
        else:
            # Default to trained PhoBERT
            label, score = ai.analyze_sentiment_trained(req.text, engine="phobert")
        
        # Map label to verdict - Logic rõ ràng dựa trên training
        # Training: label 0 = đánh giá tốt (POSITIVE), label 1 = đánh giá chưa tốt (NEGATIVE)
        label_str = str(label).upper().strip()
        
        # Xác định is_positive dựa trên label - Logic đơn giản và rõ ràng
        is_positive = label_str == "POSITIVE"
        
        # Map to verdict và category
        verdict = "Đánh giá tốt" if is_positive else "Đánh giá chưa tốt"
        sentiment_category = "Tích cực" if is_positive else "Tiêu cực"
        confidence_level = "Cao" if score > 0.8 else "Trung bình" if score > 0.6 else "Thấp"
        
        # Log để debug - quan trọng để xem model predict gì
        logger.info(f"Sentiment analysis result: text_preview='{req.text[:50]}...', label={label}, label_str={label_str}, is_positive={is_positive}, score={score:.4f}, verdict={verdict}")
        
        result = {
            "label": label,
            "score": float(score),
            "verdict": verdict,
            "engine": engine,
            "sentiment_category": sentiment_category,
            "confidence_level": confidence_level,
            "is_positive": is_positive
        }
        
        # Cache the result (1 hour TTL)
        cache.cache_sentiment(req.text, engine, result, ttl=3600)
        
        # Save to history if user is logged in
        if current_user:
            try:
                import json
                from backend.models import SentimentHistory
                
                # Ensure text is properly encoded as UTF-8 string
                def normalize_text(s):
                    if s is None:
                        return ""
                    if isinstance(s, bytes):
                        s = s.decode('utf-8', errors='replace')
                    s = str(s)
                    # Normalize Unicode and ensure valid UTF-8
                    import unicodedata
                    s = unicodedata.normalize('NFC', s)
                    # Re-encode to ensure valid UTF-8
                    s = s.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
                    return s
                
                text_utf8 = normalize_text(req.text)
                text_preview_utf8 = normalize_text(text_utf8[:200] if len(text_utf8) > 200 else text_utf8)
                verdict_utf8 = normalize_text(verdict)
                sentiment_category_utf8 = normalize_text(sentiment_category)
                confidence_level_utf8 = normalize_text(confidence_level)
                
                history = SentimentHistory(
                    user_id=current_user.id,
                    text=text_utf8,
                    text_preview=text_preview_utf8,
                    label=label_str,
                    score=float(score),
                    verdict=verdict_utf8,
                    engine=engine,
                    sentiment_category=sentiment_category_utf8,
                    confidence_level=confidence_level_utf8,
                    is_positive=is_positive,
                    result_data=json.dumps(result, ensure_ascii=False)
                )
                db.add(history)
                db.commit()
                logger.debug(f"Saved sentiment history for user {current_user.email}")
            except Exception as e:
                logger.warning(f"Failed to save sentiment history: {e}")
                db.rollback()
        
        return result
    except Exception as e:
        logger.exception("sentiment error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/summarize")
async def summarize(req: SummarizeRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    try:
        # Check cache first
        from backend.cache_service import get_cache_service
        cache = get_cache_service()
        text = req.text if isinstance(req.text, str) else "\n".join(req.text)
        max_len = req.max_len or 50
        cached_summary = cache.get_cached_summary(text, max_len)
        if cached_summary is not None:
            logger.debug(f"Returning cached summary for text: {text[:50]}...")
            return {"summary": cached_summary}
        
        summary = ai.summarize_text_cached(text, max_len=max_len)
        
        # Cache the result (1 hour TTL)
        cache.cache_summary(text, max_len, summary, ttl=3600)
        
        return {"summary": summary}
    except Exception as e:
        logger.exception("summarize error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/reply")
async def reply(req: ReplyRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    try:
        resp = ai.generate_reply_cached(req.text, max_len=req.max_len or 100)
        return {"reply": resp}
    except Exception as e:
        logger.exception("reply error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/keywords")
async def keywords(req: KeywordsRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    try:
        # Check cache first
        from backend.cache_service import get_cache_service
        cache = get_cache_service()
        texts_str = req.texts if isinstance(req.texts, str) else "\n".join(req.texts)
        top_n = req.top_n or 10
        cached_keywords = cache.get_cached_keywords(texts_str, top_n)
        if cached_keywords is not None:
            logger.debug(f"Returning cached keywords for text: {texts_str[:50]}...")
            return {"keywords": cached_keywords}
        
        kws = ai.extract_keywords_cached(texts_str, top_n=top_n)
        
        # Cache the result (1 hour TTL)
        cache.cache_keywords(texts_str, top_n, kws, ttl=3600)
        
        return {"keywords": kws}
    except Exception as e:
        logger.exception("keywords error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/topics")
async def topics(req: TopicRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    try:
        # Check cache first
        from backend.cache_service import get_cache_service
        cache = get_cache_service()
        texts = req.texts if isinstance(req.texts, list) else [req.texts]
        n_topics = req.n_topics or 8
        cached_result = cache.get_cached_topics(texts, n_topics)
        if cached_result is not None:
            logger.debug(f"Returning cached topic modeling results")
            return cached_result
        
        # use cached topic modeling that accepts joined text string
        texts_repr = "\n".join(texts)
        res = ai.topic_modeling_cached(texts_repr, n_topics=n_topics, top_n_terms=req.top_n_terms or 8)
        
        # Cache the result (1 hour TTL)
        cache.cache_topics(texts, n_topics, res, ttl=3600)
        
        return res
    except Exception as e:
        logger.exception("topics error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/urgency")
async def urgency(req: UrgencyRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    try:
        res = ai.score_urgency(req.text)
        return res
    except Exception as e:
        logger.exception("urgency error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/crawl")
def enqueue_crawl(platform: str, query: Optional[str] = None, limit: Optional[int] = 100, current_admin: User = Depends(get_current_admin)):
     """Enqueue a crawl job for a platform."""
     try:
         q = get_rq_queue()
         if not q:
             raise HTTPException(status_code=503, detail="Redis not available. Cannot enqueue job.")
         job = q.enqueue("backend.worker.crawl_platform", platform, query, limit)
         
         # Store job status in cache
         from backend.cache_service import get_cache_service
         cache = get_cache_service()
         cache.set_job_status(job.get_id(), {
             "status": "queued",
             "platform": platform,
             "query": query,
             "limit": limit,
             "created_at": time.time()
         })
         
         return {"job_id": job.get_id(), "status": "queued", "platform": platform}
     except HTTPException:
         raise
     except Exception as e:
         logger.exception("enqueue crawl failed")
         raise HTTPException(status_code=500, detail=str(e))


# Advanced AI endpoints
@app.post("/keywords/keybert")
async def keywords_keybert(req: KeywordsRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    """Extract keywords using KeyBERT"""
    try:
        from backend.ai_models_advanced import extract_keywords_keybert
        texts = req.texts if isinstance(req.texts, list) else [req.texts]
        kws = extract_keywords_keybert(texts, top_n=req.top_n or 10)
        return {"keywords": kws}
    except Exception as e:
        logger.exception("keybert keywords error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/topics/bertopic")
async def topics_bertopic(req: TopicRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    """Topic modeling using BERTopic"""
    try:
        from backend.ai_models_advanced import topic_modeling_bertopic
        texts = req.texts if isinstance(req.texts, list) else [req.texts]
        res = topic_modeling_bertopic(texts, n_topics=req.n_topics, top_n_words=req.top_n_terms)
        return res
    except Exception as e:
        logger.exception("bertopic error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/summarize/bartpho")
async def summarize_bartpho(req: SummarizeRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    """Summarize using BARTpho"""
    try:
        from backend.ai_models_advanced import summarize_bartpho
        text = req.text if isinstance(req.text, str) else "\n".join(req.text)
        summary = summarize_bartpho(text, max_length=req.max_len or 100)
        return {"summary": summary}
    except Exception as e:
        logger.exception("bartpho summarize error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/hatespeech")
async def hatespeech(req: TextRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    """Detect hate speech"""
    try:
        from backend.ai_models_advanced import detect_hatespeech
        res = detect_hatespeech(req.text)
        return res
    except Exception as e:
        logger.exception("hatespeech error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/sarcasm")
async def sarcasm(req: TextRequest, api_key: Optional[str] = Depends(get_api_key), _rl=Depends(rate_limiter)):
    """Detect sarcasm"""
    try:
        from backend.ai_models_advanced import detect_sarcasm
        res = detect_sarcasm(req.text)
        return res
    except Exception as e:
        logger.exception("sarcasm error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analysis/advanced")
async def advanced_analysis(
    req: AdvancedAnalysisRequest, 
    api_key: Optional[str] = Depends(get_api_key),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
    _rl=Depends(rate_limiter)
):
    """
    Advanced batch analysis với nhiều tính năng:
    - Sentiment analysis cho từng văn bản
    - Topic modeling
    - Keyword extraction
    - Urgency scoring
    - Hate speech detection
    - Sarcasm detection
    - Summarization
    - Statistics và insights
    """
    try:
        if not req.texts or len(req.texts) < 1:
            raise HTTPException(status_code=400, detail="Cần ít nhất 1 văn bản để phân tích")
        
        results = {
            "total_texts": len(req.texts),
            "texts_analysis": [],
            "statistics": {},
            "topics": None,
            "keywords": None,
            "summary": None
        }
        
        # Analyze each text - OPTIMIZED with parallel processing for sentiment
        text_analyses = []
        sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}
        urgency_counts = {"normal": 0, "support": 0, "escalate": 0}
        hatespeech_count = 0
        sarcasm_count = 0
        
        # Filter valid texts
        valid_texts = [(idx, text) for idx, text in enumerate(req.texts) if text and text.strip()]
        
        # OPTIMIZATION: Batch sentiment analysis for better performance
        if req.include_sentiment and valid_texts:
            try:
                import concurrent.futures
                from functools import partial
                
                def analyze_single_sentiment(idx_text_tuple):
                    idx, text = idx_text_tuple
                    try:
                        label, score = ai.analyze_sentiment_trained(text, engine="phobert")
                        l = str(label).lower()
                        is_positive = "pos" in l or "tích" in l
                        is_negative = "neg" in l or "tiêu" in l
                        return idx, {
                            "label": label,
                            "score": float(score),
                            "is_positive": is_positive,
                            "is_negative": is_negative
                        }
                    except Exception as e:
                        logger.warning(f"Sentiment analysis failed for text {idx}: {e}")
                        return idx, None
                
                # Process sentiment in parallel with caching
                from backend.cache_service import get_cache_service
                cache = get_cache_service()
                
                # Check cache for each text first
                sentiment_results = {}
                texts_to_analyze = []
                
                for idx, text in valid_texts:
                    try:
                        cache_key = f"sentiment:phobert:{hashlib.md5(text.encode('utf-8')).hexdigest()}"
                        cached = cache.get(cache_key)
                        if cached:
                            sentiment_results[idx] = cached
                            if cached.get("is_positive"):
                                sentiment_counts["positive"] += 1
                            elif cached.get("is_negative"):
                                sentiment_counts["negative"] += 1
                            else:
                                sentiment_counts["neutral"] += 1
                        else:
                            texts_to_analyze.append((idx, text))
                    except Exception as e:
                        logger.warning(f"Cache check failed for text {idx}: {e}")
                        texts_to_analyze.append((idx, text))
                
                # Analyze remaining texts in parallel
                if texts_to_analyze:
                    max_workers = min(20, len(texts_to_analyze), (os.cpu_count() or 4) * 2)
                    logger.info(f"Analyzing {len(texts_to_analyze)} texts in parallel with {max_workers} workers")
                    
                    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                        future_to_idx = {executor.submit(analyze_single_sentiment, txt): txt[0] for txt in texts_to_analyze}
                        for future in concurrent.futures.as_completed(future_to_idx):
                            idx, result = future.result()
                            if result:
                                sentiment_results[idx] = result
                                # Cache the result (1 hour)
                                try:
                                    if idx < len(req.texts):
                                        text = req.texts[idx]
                                        cache_key = f"sentiment:phobert:{hashlib.md5(text.encode('utf-8')).hexdigest()}"
                                        cache.set(cache_key, result, expire=3600)
                                except Exception as e:
                                    logger.debug(f"Failed to cache sentiment for text {idx}: {e}")
                                
                                if result["is_positive"]:
                                    sentiment_counts["positive"] += 1
                                elif result["is_negative"]:
                                    sentiment_counts["negative"] += 1
                                else:
                                    sentiment_counts["neutral"] += 1
            except Exception as e:
                logger.warning(f"Parallel sentiment analysis failed, falling back to sequential: {e}", exc_info=True)
                sentiment_results = {}
                # Fallback to sequential with caching
                try:
                    from backend.cache_service import get_cache_service
                    cache = get_cache_service()
                except:
                    cache = None
                
                for idx, text in valid_texts:
                    try:
                        if cache:
                            cache_key = f"sentiment:phobert:{hashlib.md5(text.encode('utf-8')).hexdigest()}"
                            cached = cache.get(cache_key)
                            if cached:
                                sentiment_results[idx] = cached
                                if cached.get("is_positive"):
                                    sentiment_counts["positive"] += 1
                                elif cached.get("is_negative"):
                                    sentiment_counts["negative"] += 1
                                else:
                                    sentiment_counts["neutral"] += 1
                                continue
                        
                        label, score = ai.analyze_sentiment_trained(text, engine="phobert")
                        l = str(label).lower()
                        is_positive = "pos" in l or "tích" in l
                        is_negative = "neg" in l or "tiêu" in l
                        result = {
                            "label": label,
                            "score": float(score),
                            "is_positive": is_positive,
                            "is_negative": is_negative
                        }
                        sentiment_results[idx] = result
                        if cache:
                            try:
                                cache_key = f"sentiment:phobert:{hashlib.md5(text.encode('utf-8')).hexdigest()}"
                                cache.set(cache_key, result, expire=3600)
                            except:
                                pass
                    except Exception as e2:
                        logger.warning(f"Sentiment analysis failed for text {idx}: {e2}")
        
        # Process each text (other features sequentially for now)
        for idx, text in valid_texts:
            text_result = {
                "index": idx,
                "text": text[:200] + "..." if len(text) > 200 else text,
                "full_text": text
            }
            
            # Add sentiment if available
            if req.include_sentiment and idx in sentiment_results:
                text_result["sentiment"] = sentiment_results[idx]
            
            # Urgency scoring (only if enabled and not too many texts)
            if req.include_urgency and len(valid_texts) <= 100:
                try:
                    urg = ai.score_urgency(text)
                    routing = urg.get("routing", "normal")
                    urgency_counts[routing] = urgency_counts.get(routing, 0) + 1
                    text_result["urgency"] = urg
                except Exception as e:
                    logger.warning(f"Urgency scoring failed for text {idx}: {e}")
            
            # Hate speech detection (only if enabled and not too many texts)
            if req.include_hatespeech and len(valid_texts) <= 50:
                try:
                    from backend.ai_models_advanced import detect_hatespeech
                    hate = detect_hatespeech(text)
                    if hate.get("is_hatespeech"):
                        hatespeech_count += 1
                    text_result["hatespeech"] = hate
                except Exception as e:
                    logger.warning(f"Hate speech detection failed for text {idx}: {e}")
            
            # Sarcasm detection (only if enabled and not too many texts)
            if req.include_sarcasm and len(valid_texts) <= 50:
                try:
                    from backend.ai_models_advanced import detect_sarcasm
                    sarc = detect_sarcasm(text)
                    if sarc.get("is_sarcastic"):
                        sarcasm_count += 1
                    text_result["sarcasm"] = sarc
                except Exception as e:
                    logger.warning(f"Sarcasm detection failed for text {idx}: {e}")
            
            # Summarization (only first 5 for performance)
            if req.include_summary and idx < 5:
                try:
                    summary = ai.summarize_text_cached(text, max_len=50)
                    text_result["summary"] = summary
                except Exception as e:
                    logger.warning(f"Summarization failed for text {idx}: {e}")
            
            text_analyses.append(text_result)
        
        results["texts_analysis"] = text_analyses
        
        # Topic modeling (if multiple texts) - OPTIMIZED: with caching and better error handling
        if req.include_topics and len(valid_texts) >= 2:
            try:
                # Check cache first
                from backend.cache_service import get_cache_service
                cache = get_cache_service()
                texts_list = [t[1] for t in valid_texts]
                n_topics = min(req.n_topics or 5, 5)
                top_n_terms = min(req.top_n_keywords or 5, 5)
                
                # Try to get from cache
                cached_topics = cache.get_cached_topics(texts_list, n_topics)
                if cached_topics is not None:
                    logger.debug(f"Using cached topic modeling results for {len(valid_texts)} texts")
                    results["topics"] = cached_topics
                else:
                    # Use simpler model for large batches
                    if req.use_advanced_models and len(valid_texts) <= 50:
                        from backend.ai_models_advanced import topic_modeling_bertopic
                        topics_result = topic_modeling_bertopic(
                            texts_list, 
                            n_topics=n_topics,
                            top_n_words=top_n_terms
                        )
                    else:
                        # Use faster cached method (now optimized for speed)
                        topics_result = ai.topic_modeling_cached(
                            "\n".join(texts_list),
                            n_topics=n_topics,
                            top_n_terms=top_n_terms
                        )
                    
                    # Cache the result (1 hour TTL)
                    cache.cache_topics(texts_list, n_topics, topics_result, ttl=3600)
                    results["topics"] = topics_result
                    
            except Exception as e:
                logger.warning(f"Topic modeling failed: {e}", exc_info=True)
                # Don't fail the entire request, just skip topics
                results["topics"] = {"topics": [], "labels": [0] * len(valid_texts), "error": str(e)}
        
        # Keyword extraction - OPTIMIZED: only for reasonable sizes
        if req.include_keywords and len(valid_texts) <= 200:
            try:
                # Use simpler model for large batches
                if req.use_advanced_models and len(valid_texts) <= 50:
                    from backend.ai_models_advanced import extract_keywords_keybert
                    keywords_list = extract_keywords_keybert(
                        [t[1] for t in valid_texts],
                        top_n=min(req.top_n_keywords or 5, 5)  # Limit to 5 keywords max
                    )
                else:
                    # Use faster cached method for larger batches
                    keywords_list = ai.extract_keywords_cached(
                        "\n".join([t[1] for t in valid_texts]),
                        top_n=min(req.top_n_keywords or 5, 5)
                    )
                results["keywords"] = {"keywords": keywords_list}
            except Exception as e:
                logger.warning(f"Keyword extraction failed: {e}")
        
        # Calculate statistics
        total_analyzed = len(text_analyses)
        
        # Calculate average scores
        sentiment_scores = [t.get("sentiment", {}).get("score", 0) for t in text_analyses if t.get("sentiment")]
        urgency_scores = [t.get("urgency", {}).get("score", 0) for t in text_analyses if t.get("urgency")]
        
        # Topic distribution (if topics available)
        topic_distribution = {}
        if results.get("topics") and results["topics"].get("labels"):
            for label in results["topics"]["labels"]:
                topic_distribution[label] = topic_distribution.get(label, 0) + 1
        
        results["statistics"] = {
            "total_texts": total_analyzed,
            "sentiment_distribution": {
                "positive": sentiment_counts["positive"],
                "negative": sentiment_counts["negative"],
                "neutral": sentiment_counts["neutral"],
                "positive_percentage": round(sentiment_counts["positive"] / total_analyzed * 100, 2) if total_analyzed > 0 else 0,
                "negative_percentage": round(sentiment_counts["negative"] / total_analyzed * 100, 2) if total_analyzed > 0 else 0,
                "neutral_percentage": round(sentiment_counts["neutral"] / total_analyzed * 100, 2) if total_analyzed > 0 else 0,
            },
            "urgency_distribution": urgency_counts,
            "hatespeech_count": hatespeech_count,
            "hatespeech_percentage": round(hatespeech_count / total_analyzed * 100, 2) if total_analyzed > 0 else 0,
            "sarcasm_count": sarcasm_count,
            "sarcasm_percentage": round(sarcasm_count / total_analyzed * 100, 2) if total_analyzed > 0 else 0,
            "average_sentiment_score": sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0,
            "average_urgency_score": sum(urgency_scores) / len(urgency_scores) if urgency_scores else 0,
            "topic_distribution": topic_distribution,
            "insights": {
                "most_common_sentiment": max(sentiment_counts.items(), key=lambda x: x[1])[0] if sentiment_counts else "neutral",
                "high_urgency_count": urgency_counts.get("escalate", 0),
                "risk_texts_count": hatespeech_count + urgency_counts.get("escalate", 0),
                "overall_sentiment": "positive" if sentiment_counts["positive"] > sentiment_counts["negative"] else "negative" if sentiment_counts["negative"] > sentiment_counts["positive"] else "neutral"
            }
        }
        
        # Save to history if user is logged in
        if current_user:
            try:
                import json
                from backend.models import SentimentHistory
                
                # Helper function for text normalization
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
                
                # Save each analyzed text to history
                saved_count = 0
                for text_analysis in text_analyses:
                    if text_analysis.get("sentiment"):
                        sentiment = text_analysis["sentiment"]
                        text = text_analysis.get("full_text", text_analysis.get("text", ""))
                        if text and text.strip():
                            text_utf8 = normalize_text(text)
                            text_preview_utf8 = normalize_text(text_utf8[:200] if len(text_utf8) > 200 else text_utf8)
                            label_str = str(sentiment.get("label", "")).upper()
                            is_positive = sentiment.get("is_positive", False)
                            verdict = "Đánh giá tốt" if is_positive else "Đánh giá chưa tốt"
                            sentiment_category = "Tích cực" if is_positive else "Tiêu cực"
                            confidence_level = "Cao" if sentiment.get("score", 0) > 0.8 else "Trung bình" if sentiment.get("score", 0) > 0.6 else "Thấp"
                            
                            history = SentimentHistory(
                                user_id=current_user.id,
                                text=text_utf8,
                                text_preview=text_preview_utf8,
                                label=label_str,
                                score=float(sentiment.get("score", 0)),
                                verdict=normalize_text(verdict),
                                engine="phobert",
                                sentiment_category=normalize_text(sentiment_category),
                                confidence_level=normalize_text(confidence_level),
                                is_positive=is_positive,
                                result_data=json.dumps({
                                    "analysis_type": "advanced",
                                    "text_index": text_analysis.get("index"),
                                    "full_result": text_analysis
                                }, ensure_ascii=False)
                            )
                            db.add(history)
                            saved_count += 1
                
                db.commit()
                logger.debug(f"Saved {saved_count} advanced analysis records to history for user {current_user.email}")
            except Exception as e:
                logger.warning(f"Failed to save advanced analysis history: {e}")
                try:
                    db.rollback()
                except:
                    pass
        
        return results
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("advanced_analysis error")
        # Try to return partial results if available
        if 'results' in locals() and results.get("texts_analysis"):
            logger.warning(f"Returning partial results due to error: {e}")
            results["error"] = str(e)
            results["partial"] = True
            return results
        raise HTTPException(status_code=500, detail=str(e))


# Search endpoints
@app.get("/search")
async def search(
    q: str,
    type: Optional[str] = "all",
    sentiment: Optional[str] = None,
    limit: Optional[int] = 50,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """Global search across all data types"""
    # Return empty results if user is not authenticated
    # This endpoint is public - no authentication required
    if not current_user:
        logger.info(f"Search request from unauthenticated user: query='{q}'")
        return {
            "query": q or "",
            "type": type,
            "results": {
                "history": [],
                "total": 0
            }
        }
    
    if not q or len(q.strip()) < 1:
        return {
            "query": q,
            "type": type,
            "results": {
                "history": [],
                "total": 0
            }
        }
    
    filters = {
        "sentiment": sentiment,
        "limit": min(limit, 100)  # Max 100 results
    }
    
    if type == "all" or type == "history":
        results = SearchService.search_all(db, current_user.id, q.strip(), filters)
    else:
        results = {"history": [], "total": 0}
    
    return {
        "query": q,
        "type": type,
        "results": results
    }


@app.get("/search/suggestions")
async def search_suggestions(
    q: str,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """Get search suggestions"""
    if not current_user or not q or len(q.strip()) < 2:
        return {"suggestions": []}
    
    # Simple suggestions based on recent history
    suggestions = []
    try:
        recent = db.query(SentimentHistory).filter(
            SentimentHistory.user_id == current_user.id,
            SentimentHistory.text_preview.ilike(f"%{q.strip()}%")
        ).limit(5).all()
        
        suggestions = [
            r.text_preview[:50] + "..." if len(r.text_preview) > 50 else r.text_preview
            for r in recent
        ]
    except:
        pass
    
    return {"suggestions": suggestions}


# === Chatbot Test Endpoint ===
@app.get("/chatbot/test")
async def test_chatbot(
    api_key: Optional[str] = Depends(get_api_key),
    _rl=Depends(rate_limiter)
):
    """Test chatbot endpoint - returns a simple test response"""
    try:
        from backend.chatbot_service import get_chatbot_response
        
        test_query = "Xin chào"
        response = get_chatbot_response(test_query, [])
        
        return {
            "status": "ok",
            "test_query": test_query,
            "response": response,
            "message": "Chatbot is working correctly"
        }
    except Exception as e:
        logger.exception("Chatbot test error")
        return {
            "status": "error",
            "error": str(e),
            "message": "Chatbot test failed"
        }


# === Job Status Endpoints ===
@app.get("/jobs/{job_id}/status")
async def get_job_status(job_id: str):
    """Get status of a background job"""
    try:
        from backend.cache_service import get_cache_service
        from rq import Queue
        from backend.redis_service import get_redis_client
        
        cache = get_cache_service()
        job_status = cache.get_job_status(job_id)
        
        if not job_status:
            # Try to get from RQ directly
            redis_client = get_redis_client()
            if redis_client:
                try:
                    q = Queue(connection=redis_client)
                    job = q.fetch_job(job_id)
                    if job:
                        job_status = {
                            "status": job.get_status(),
                            "result": job.result if job.is_finished else None,
                            "error": str(job.exc_info) if job.is_failed else None,
                            "created_at": job.created_at.timestamp() if job.created_at else None,
                            "started_at": job.started_at.timestamp() if job.started_at else None,
                            "ended_at": job.ended_at.timestamp() if job.ended_at else None,
                        }
                        # Update cache
                        cache.set_job_status(job_id, job_status)
                except Exception as e:
                    logger.warning(f"Could not fetch job from RQ: {e}")
        
        if not job_status:
            raise HTTPException(status_code=404, detail="Job not found")
        
        return job_status
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("get_job_status error")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    # Run with: python backend/app_api.py
    uvicorn.run(app, host="0.0.0.0", port=8000)
