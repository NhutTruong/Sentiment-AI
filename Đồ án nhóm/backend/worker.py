import os
from redis import Redis
from rq import Queue
from backend.db import SessionLocal
from backend.models import Complaint, AnalysisResult
from backend.redis_service import get_rq_queue, init_redis
import backend.ai_utils as ai

# Worker tasks

def process_complaint(complaint_id: int):
    """Background task: run analysis for a complaint and store results."""
    db = SessionLocal()
    try:
        c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not c:
            return {"error": "complaint not found"}
        text = c.text
        # run analysis using trained PhoBERT model
        sentiment_label, sentiment_score = ai.analyze_sentiment_trained(text, engine="phobert")
        summary = ai.summarize_text(text)
        keywords = ", ".join(ai.extract_keywords([text], top_n=6))
        urg = ai.score_urgency(text)

        analysis = AnalysisResult(
            complaint_id=complaint_id,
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
        return {"analysis_id": analysis.id}
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()


# RAG index builder
def build_rag_index(docs: list, ids: list = None, name: str = "default"):
    """Background job: build and persist RAG index from docs and ids.
    This is a thin wrapper around rag.build_index_from_list so it can be enqueued in RQ.
    """
    try:
        import backend.rag as rag
        if ids is None:
            ids = [str(i) for i in range(len(docs))]
        res = rag.build_index_from_list(docs, ids=ids, name=name, overwrite=True)
        # save docs metadata as well
        try:
            idx = rag._default_index
            idx._docs = {str(i): d for i, d in zip(ids, docs)}
            idx.save_docs(name)
        except Exception:
            pass
        return {"result": res}
    except Exception as e:
        return {"error": str(e)}


# --- Crawlers ---

def crawl_platform(platform: str, query: str = None, limit: int = 100, **kwargs):
    """Crawl data from platform and store as complaints.
    This function is intended to be run as a background job.
    """
    try:
        from backend.crawlers import crawl_platform as _crawl_platform
        
        # Crawl data from platform
        crawled_data = _crawl_platform(platform, query or "", limit, **kwargs)
        
        # Store in database
        db = SessionLocal()
        try:
            created = 0
            for item in crawled_data:
                text = item.get("text", "")
                if text:
                    c = Complaint(
                        user_id=None,
                        text=text,
                        processed_text=text
                    )
                    db.add(c)
                    created += 1
                    
                    # Auto-commit every 10 items
                    if created % 10 == 0:
                        db.commit()
            
            db.commit()
            
            # Enqueue analysis for new complaints
            if created > 0:
                new_complaints = db.query(Complaint).order_by(Complaint.id.desc()).limit(created).all()
                try:
                    # Try to get RQ queue (will initialize if needed)
                    q = get_rq_queue()
                    if q:
                        for complaint in new_complaints:
                            q.enqueue("backend.worker.process_complaint", complaint.id)
                except Exception:
                    pass  # Redis not available, skip background processing
            
            return {"created": created, "platform": platform, "query": query}
        finally:
            db.close()
    except Exception as e:
        import logging
        logging.exception("crawl_platform error")
        return {"error": str(e), "created": 0}
