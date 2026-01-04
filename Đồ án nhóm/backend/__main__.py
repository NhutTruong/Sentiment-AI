"""
Backend Main Entry Point
Run with: python -m backend.app_api
This is equivalent to: python -m uvicorn app_api:app --reload --host 0.0.0.0 --port 8000
"""

import sys
import os
from pathlib import Path

# Add the project root directory to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    import uvicorn
    
    # Get configuration from environment or use defaults
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 8000))
    reload = os.environ.get("RELOAD", "true").lower() in ("true", "1", "yes")
    
    print("=" * 70)
    print("🚀 Starting Sentiview Backend Server")
    print("=" * 70)
    print(f"📍 Host: {host}")
    print(f"🔌 Port: {port}")
    print(f"🔄 Reload: {reload}")
    print("=" * 70)
    print("\n💡 Tip: Press Ctrl+C to stop the server")
    print("=" * 70)
    print()
    
    # Run uvicorn server
    # Use 'backend.app_api:app' to import from the backend package
    uvicorn.run(
        "backend.app_api:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )
