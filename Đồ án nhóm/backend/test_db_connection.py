#!/usr/bin/env python
"""
Script để test kết nối SQL Server
Chạy: python -m backend.test_db_connection
"""

import sys
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_connection():
    """Test database connection"""
    try:
        from backend.db import engine, Base
        from backend.config import DATABASE_URL
        from sqlalchemy import text, inspect
        
        print("=" * 60)
        print("🔍 Testing SQL Server Connection")
        print("=" * 60)
        
        # Show connection string (masked)
        masked_url = DATABASE_URL
        if "@" in masked_url:
            parts = masked_url.split("@")
            if "://" in parts[0]:
                user_pass = parts[0].split("://")[-1]
                if ":" in user_pass:
                    user, _ = user_pass.split(":", 1)
                    masked_url = masked_url.replace(user_pass, f"{user}:***")
        print(f"📌 Connection String: {masked_url}")
        print()
        
        # Test connection
        print("1️⃣ Testing basic connection...")
        with engine.connect() as conn:
            result = conn.execute(text("SELECT @@VERSION as version"))
            version = result.fetchone()[0]
            print(f"   ✅ Connected successfully!")
            print(f"   📊 SQL Server Version: {version[:50]}...")
        
        # Test database
        print("\n2️⃣ Testing database access...")
        with engine.connect() as conn:
            result = conn.execute(text("SELECT DB_NAME() as db_name"))
            db_name = result.fetchone()[0]
            print(f"   ✅ Current database: {db_name}")
        
        # Check tables
        print("\n3️⃣ Checking existing tables...")
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        if tables:
            print(f"   ✅ Found {len(tables)} tables:")
            for table in tables:
                print(f"      - {table}")
        else:
            print("   ℹ️  No tables found. Run init_db() to create tables.")
        
        # Test table creation
        print("\n4️⃣ Testing table creation capability...")
        try:
            from backend.models import User, Complaint, AnalysisResult
            Base.metadata.create_all(bind=engine, checkfirst=True)
            print("   ✅ Can create tables successfully")
        except Exception as e:
            print(f"   ⚠️  Warning: {e}")
        
        print("\n" + "=" * 60)
        print("✅ All tests passed! Database connection is working.")
        print("=" * 60)
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   Make sure you're running from the project root directory")
        return False
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("\n💡 Troubleshooting:")
        print("   1. Check SQL Server is running")
        print("   2. Verify ODBC Driver 18 is installed")
        print("   3. Check database 'Sentiview' exists")
        print("   4. Verify Windows Authentication or SQL credentials")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)

