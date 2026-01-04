"""
Quick system test script - Test all imports and basic functionality
Run: python backend/test_system.py
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test all critical imports"""
    errors = []
    warnings = []
    
    print("=" * 60)
    print("Testing Backend Imports...")
    print("=" * 60)
    
    # Core modules
    modules_to_test = [
        ("backend.app_api", "Main API"),
        ("backend.ai_utils", "AI Utils"),
        ("backend.config", "Config"),
        ("backend.db", "Database"),
        ("backend.models", "Models"),
        ("backend.auth", "Auth"),
        ("backend.crawlers", "Crawlers"),
        ("backend.rag", "RAG"),
    ]
    
    for module_name, description in modules_to_test:
        try:
            __import__(module_name)
            print(f"✅ {description:20} - OK")
        except Exception as e:
            print(f"❌ {description:20} - ERROR: {e}")
            errors.append((module_name, str(e)))
    
    # New modules
    new_modules = [
        ("backend.recommendation_engine", "Recommendation Engine"),
        ("backend.shop_analytics", "Shop Analytics"),
        ("backend.export_service", "Export Service"),
        ("backend.product_tracking", "Product Tracking"),
        ("backend.alert_system", "Alert System"),
        ("backend.cache_service", "Cache Service"),
        ("backend.dashboard_api", "Dashboard API"),
        ("backend.webhook_service", "Webhook Service"),
        ("backend.rate_limit", "Rate Limiter"),
    ]
    
    print("\n" + "=" * 60)
    print("Testing New Modules...")
    print("=" * 60)
    
    for module_name, description in new_modules:
        try:
            __import__(module_name)
            print(f"✅ {description:20} - OK")
        except Exception as e:
            print(f"⚠️  {description:20} - WARNING: {e}")
            warnings.append((module_name, str(e)))
    
    # Endpoint modules
    endpoint_modules = [
        ("backend.recommendation_endpoints", "Recommendation Endpoints"),
        ("backend.additional_endpoints", "Additional Endpoints"),
    ]
    
    print("\n" + "=" * 60)
    print("Testing Endpoint Modules...")
    print("=" * 60)
    
    for module_name, description in endpoint_modules:
        try:
            __import__(module_name)
            print(f"✅ {description:20} - OK")
        except Exception as e:
            print(f"⚠️  {description:20} - WARNING: {e}")
            warnings.append((module_name, str(e)))
    
    # Test singleton functions
    print("\n" + "=" * 60)
    print("Testing Singleton Functions...")
    print("=" * 60)
    
    try:
        from backend.recommendation_engine import get_recommendation_engine
        engine = get_recommendation_engine()
        print("✅ Recommendation Engine - OK")
    except Exception as e:
        print(f"❌ Recommendation Engine - ERROR: {e}")
        errors.append(("get_recommendation_engine", str(e)))
    
    try:
        from backend.shop_analytics import get_shop_analytics
        analytics = get_shop_analytics()
        print("✅ Shop Analytics - OK")
    except Exception as e:
        print(f"❌ Shop Analytics - ERROR: {e}")
        errors.append(("get_shop_analytics", str(e)))
    
    try:
        from backend.product_tracking import get_product_tracker
        tracker = get_product_tracker()
        print("✅ Product Tracker - OK")
    except Exception as e:
        print(f"❌ Product Tracker - ERROR: {e}")
        errors.append(("get_product_tracker", str(e)))
    
    try:
        from backend.alert_system import get_alert_system
        alerts = get_alert_system()
        print("✅ Alert System - OK")
    except Exception as e:
        print(f"❌ Alert System - ERROR: {e}")
        errors.append(("get_alert_system", str(e)))
    
    try:
        from backend.export_service import get_export_service
        export = get_export_service()
        print("✅ Export Service - OK")
    except Exception as e:
        print(f"❌ Export Service - ERROR: {e}")
        errors.append(("get_export_service", str(e)))
    
    try:
        from backend.cache_service import get_cache_service
        cache = get_cache_service()
        print("✅ Cache Service - OK")
    except Exception as e:
        print(f"⚠️  Cache Service - WARNING: {e} (Redis may not be available)")
        warnings.append(("get_cache_service", str(e)))
    
    try:
        from backend.dashboard_api import get_dashboard_api
        dashboard = get_dashboard_api()
        print("✅ Dashboard API - OK")
    except Exception as e:
        print(f"❌ Dashboard API - ERROR: {e}")
        errors.append(("get_dashboard_api", str(e)))
    
    try:
        from backend.webhook_service import get_webhook_service
        webhook = get_webhook_service()
        print("✅ Webhook Service - OK")
    except Exception as e:
        print(f"❌ Webhook Service - ERROR: {e}")
        errors.append(("get_webhook_service", str(e)))
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"✅ Successful: {len(modules_to_test) + len(new_modules) + len(endpoint_modules) - len(errors) - len(warnings)}")
    if warnings:
        print(f"⚠️  Warnings: {len(warnings)}")
    if errors:
        print(f"❌ Errors: {len(errors)}")
    
    if errors:
        print("\n" + "=" * 60)
        print("ERRORS DETAILS:")
        print("=" * 60)
        for module, error in errors:
            print(f"\n{module}:")
            print(f"  {error}")
    
    if warnings:
        print("\n" + "=" * 60)
        print("WARNINGS (may be OK):")
        print("=" * 60)
        for module, warning in warnings:
            print(f"\n{module}:")
            print(f"  {warning}")
    
    return len(errors) == 0


def test_database():
    """Test database connection"""
    print("\n" + "=" * 60)
    print("Testing Database Connection...")
    print("=" * 60)
    
    try:
        from backend.db import engine, SessionLocal
        from sqlalchemy import text
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            result.fetchone()
        print("✅ Database connection - OK")
        
        # Test ProductSnapshot table
        try:
            from backend.product_tracking import ProductSnapshot
            from backend.db import Base
            # Try to create table if not exists
            Base.metadata.create_all(bind=engine)
            print("✅ ProductSnapshot table - OK")
        except Exception as e:
            print(f"⚠️  ProductSnapshot table - WARNING: {e}")
        
        return True
    except Exception as e:
        print(f"❌ Database connection - ERROR: {e}")
        return False


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("SENTIVIEW AI - SYSTEM TEST")
    print("=" * 60 + "\n")
    
    imports_ok = test_imports()
    db_ok = test_database()
    
    print("\n" + "=" * 60)
    if imports_ok and db_ok:
        print("✅ ALL TESTS PASSED - System ready to run!")
    elif imports_ok:
        print("⚠️  IMPORTS OK but database has issues")
    else:
        print("❌ SOME TESTS FAILED - Please check errors above")
    print("=" * 60 + "\n")

