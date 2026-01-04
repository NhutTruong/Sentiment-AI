"""
Setup script to ensure ActivityLog table exists
Run: python -m backend.setup_activity_logging
"""

from backend.db import init_db, engine
from backend.models import User, Complaint, AnalysisResult, ActivityLog
from backend.logging_config import get_logger

logger = get_logger(__name__)

def setup_activity_logging():
    """Ensure ActivityLog table exists in database"""
    try:
        # Import all models to register them
        logger.info("Importing models...")
        
        # Check if table exists
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        if "activity_logs" in tables:
            logger.info("✅ ActivityLog table already exists")
        else:
            logger.info("Creating ActivityLog table...")
            # Create all tables
            init_db()
            logger.info("✅ ActivityLog table created successfully")
        
        # Verify table structure
        if "activity_logs" in tables or ActivityLog.__table__.exists(engine):
            logger.info("✅ ActivityLog table verified")
            
            # Show table info
            columns = inspector.get_columns("activity_logs")
            logger.info(f"   Columns: {[col['name'] for col in columns]}")
            
            return True
        else:
            logger.error("❌ ActivityLog table not found after creation")
            return False
            
    except Exception as e:
        logger.error(f"❌ Failed to setup ActivityLog: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("="*60)
    print("SETTING UP ACTIVITY LOGGING")
    print("="*60)
    
    success = setup_activity_logging()
    
    if success:
        print("\n✅ Setup complete! Activity logging is ready.")
        print("\nNext steps:")
        print("1. Restart server: python -m backend.app_api")
        print("2. Register a user: POST /auth/register")
        print("3. Login: POST /auth/token")
        print("4. Use API with token to generate activities")
        print("5. View activities: GET /activities/me")
    else:
        print("\n❌ Setup failed. Check logs above for details.")
    
    print("="*60)

