"""
Test script to verify notifications router is working
Run this to check if router can be imported and registered
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    print("Testing notifications router import...")
    from backend.notifications_endpoints import router
    print(f"✅ Router imported successfully")
    print(f"   Prefix: {router.prefix}")
    print(f"   Tags: {router.tags}")
    print(f"   Routes: {len(router.routes)}")
    
    # List all routes
    print("\nRoutes:")
    for route in router.routes:
        if hasattr(route, 'path') and hasattr(route, 'methods'):
            methods = ', '.join(route.methods) if route.methods else 'N/A'
            print(f"   {methods:10} {route.path}")
    
    # Test models import
    print("\nTesting models import...")
    from backend.models import Notification, NotificationPreference
    print("✅ Models imported successfully")
    
    print("\n✅ All checks passed! Router should work.")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

