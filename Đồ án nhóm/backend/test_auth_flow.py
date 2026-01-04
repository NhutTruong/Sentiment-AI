"""
Test script to verify authentication and activity logging flow
Run this to test: python -m backend.test_auth_flow

IMPORTANT: Make sure the server is running first!
Start server: python -m backend.app_api
"""

import requests
import json
import sys
import time
from backend.db import SessionLocal, init_db
from backend.models import User, ActivityLog
from backend.logging_config import get_logger

logger = get_logger(__name__)

BASE_URL = "http://localhost:8000"

def check_server_running(max_retries=3, retry_delay=1):
    """Check if server is running, with retries"""
    print("Checking if server is running...")
    for i in range(max_retries):
        try:
            response = requests.get(f"{BASE_URL}/health/live", timeout=2)
            if response.status_code == 200:
                print("   ✅ Server is running!")
                return True
        except requests.exceptions.ConnectionError:
            if i < max_retries - 1:
                print(f"   ⏳ Server not responding, retrying in {retry_delay}s... ({i+1}/{max_retries})")
                time.sleep(retry_delay)
            else:
                print("   ❌ Server is not running!")
                return False
        except Exception as e:
            print(f"   ⚠️  Error checking server: {e}")
            return False
    return False

def test_register_and_login():
    """Test complete flow: register -> login -> check activities"""
    
    print("\n" + "="*60)
    print("TESTING AUTHENTICATION & ACTIVITY LOGGING FLOW")
    print("="*60 + "\n")
    
    # Check server first
    if not check_server_running():
        print("\n" + "="*60)
        print("❌ SERVER NOT RUNNING")
        print("="*60)
        print("\nPlease start the server first:")
        print("   python -m backend.app_api")
        print("\nThen run this test again:")
        print("   python -m backend.test_auth_flow")
        print("="*60 + "\n")
        return False
    
    # Step 1: Register (or use existing user)
    print("1. Testing Registration...")
    register_data = {
        "email": "test_user@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
        if response.status_code == 200:
            user_data = response.json()
            print(f"   ✅ Registration successful!")
            print(f"   User ID: {user_data.get('id')}")
            print(f"   Email: {user_data.get('email')}")
        elif response.status_code == 400:
            try:
                error_detail = response.json().get("detail", "") or response.json().get("error", "")
            except:
                error_detail = response.text
            if "already exists" in error_detail.lower():
                print(f"   ⚠️  User already exists (this is OK), continuing with login...")
                # User exists, we can continue with login - this is not a failure
            else:
                print(f"   ❌ Registration failed: {error_detail}")
                print(f"   Response: {response.text}")
                return False
        else:
            print(f"   ❌ Registration failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except requests.exceptions.ConnectionError as e:
        print(f"   ❌ Cannot connect to server: {e}")
        print(f"   Make sure server is running: python -m backend.app_api")
        return False
    except Exception as e:
        print(f"   ❌ Registration error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 2: Login
    print("\n2. Testing Login...")
    login_data = {
        "username": register_data["email"],
        "password": register_data["password"]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/token",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        if response.status_code == 200:
            token_data = response.json()
            token = token_data.get("access_token")
            print(f"   ✅ Login successful!")
            print(f"   Token: {token[:20]}...")
        else:
            print(f"   ❌ Login failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except requests.exceptions.ConnectionError as e:
        print(f"   ❌ Cannot connect to server: {e}")
        print(f"   Make sure server is running: python -m backend.app_api")
        return False
    except Exception as e:
        print(f"   ❌ Login error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 3: Check activities
    print("\n3. Testing Activity Logging...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # Make a request that should be logged
        response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        print(f"   ✅ Made authenticated request to /auth/me")
        
        # Wait a bit for logging to complete
        import time
        time.sleep(0.5)
        
        # Check activities
        response = requests.get(f"{BASE_URL}/activities/me", headers=headers)
        if response.status_code == 200:
            activities = response.json()
            print(f"   ✅ Retrieved {len(activities)} activities")
            
            if activities:
                print(f"\n   Recent activities:")
                for i, activity in enumerate(activities[:5], 1):
                    print(f"   {i}. {activity.get('activity_type')} - {activity.get('endpoint')} ({activity.get('method')})")
                    print(f"      Time: {activity.get('created_at')}")
            else:
                print(f"   ⚠️  No activities found (might need to wait or check middleware)")
        else:
            print(f"   ⚠️  Could not retrieve activities: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Activity check error: {e}")
    
    # Step 4: Check database directly
    print("\n4. Checking Database...")
    try:
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.email == register_data["email"]).first()
            if user:
                print(f"   ✅ User found in database: ID={user.id}, Email={user.email}")
                
                activities = db.query(ActivityLog).filter(ActivityLog.user_id == user.id).all()
                print(f"   ✅ Found {len(activities)} activity logs in database")
                
                if activities:
                    print(f"\n   Database activities:")
                    for i, activity in enumerate(activities[:5], 1):
                        print(f"   {i}. {activity.activity_type} - {activity.endpoint} ({activity.method})")
                        print(f"      Status: {activity.response_status}, Duration: {activity.duration_ms}ms")
            else:
                print(f"   ❌ User not found in database")
        finally:
            db.close()
    except Exception as e:
        print(f"   ❌ Database check error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60 + "\n")
    
    return True

if __name__ == "__main__":
    print("="*60)
    print("AUTHENTICATION & ACTIVITY LOGGING TEST")
    print("="*60)
    print("\n⚠️  IMPORTANT: Make sure the server is running!")
    print("   Start server: python -m backend.app_api")
    print("   Then run this test in another terminal\n")
    
    # Ensure database is initialized
    try:
        init_db()
        print("✓ Database initialized\n")
    except Exception as e:
        print(f"⚠️  Database initialization warning: {e}\n")
    
    success = test_register_and_login()
    
    if success:
        print("\n✅ All tests completed!")
    else:
        print("\n❌ Some tests failed. Check the output above.")
        sys.exit(1)

