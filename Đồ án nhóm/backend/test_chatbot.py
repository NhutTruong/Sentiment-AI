#!/usr/bin/env python3
"""
Script để test chatbot nhanh chóng
Sử dụng: python backend/test_chatbot.py
"""

import os
import sys
import requests
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def test_chatbot():
    """Test chatbot endpoint"""
    base_url = os.environ.get("API_BASE_URL", "http://localhost:8000")
    
    print("=" * 70)
    print("🤖 Testing Sentiview Chatbot")
    print("=" * 70)
    print(f"API URL: {base_url}\n")
    
    # Test 1: Health check
    print("1️⃣ Testing chatbot health...")
    try:
        response = requests.get(f"{base_url}/chatbot/test", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Status: {data.get('status', 'unknown')}")
            print(f"   📝 Response: {data.get('response', '')[:100]}...")
        else:
            print(f"   ⚠️  Status code: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("   ❌ Cannot connect to server. Is the server running?")
        print("   💡 Start server with: python -m backend.app_api")
        return
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return
    
    print()
    
    # Test 2: Simple chat
    print("2️⃣ Testing simple chat...")
    try:
        response = requests.post(
            f"{base_url}/rag/chat",
            json={
                "query": "Xin chào, bạn là ai?",
                "conversation_history": [],
                "top_k": 3
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Chat successful!")
            print(f"   💬 Query: Xin chào, bạn là ai?")
            print(f"   🤖 Answer: {data.get('answer', '')[:200]}...")
            print(f"   📚 Has RAG context: {data.get('has_rag_context', False)}")
        else:
            print(f"   ⚠️  Status code: {response.status_code}")
            print(f"   📄 Response: {response.text[:200]}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print()
    
    # Test 3: Check API keys
    print("3️⃣ Checking API keys configuration...")
    openai_key = os.environ.get("OPENAI_API_KEY")
    gemini_key = os.environ.get("GEMINI_API_KEY")
    hf_token = os.environ.get("HF_TOKEN")
    provider = os.environ.get("CHATBOT_PROVIDER", "openai")
    
    print(f"   Provider: {provider}")
    if openai_key:
        masked_key = openai_key[:10] + "..." + openai_key[-4:] if len(openai_key) > 14 else "***"
        print(f"   ✅ OpenAI API Key: {masked_key}")
    else:
        print(f"   ⚠️  OpenAI API Key: Not set")
    
    if gemini_key:
        masked_key = gemini_key[:10] + "..." + gemini_key[-4:] if len(gemini_key) > 14 else "***"
        print(f"   ✅ Gemini API Key: {masked_key}")
    else:
        print(f"   ⚠️  Gemini API Key: Not set")
    
    if hf_token:
        masked_token = hf_token[:10] + "..." + hf_token[-4:] if len(hf_token) > 14 else "***"
        print(f"   ✅ HuggingFace Token: {masked_token}")
    else:
        print(f"   ⚠️  HuggingFace Token: Not set")
    
    if not openai_key and not gemini_key and not hf_token:
        print()
        print("   💡 Tip: Chatbot will use fallback mode (rule-based responses)")
        print("   📖 See CHATBOT_SETUP.md for API key setup instructions")
    
    print()
    print("=" * 70)
    print("✅ Test completed!")
    print("=" * 70)
    print()
    print("📚 Documentation:")
    print("   - Quick Start: backend/QUICK_START_CHATBOT.md")
    print("   - Full Guide: backend/CHATBOT_SETUP.md")
    print()

if __name__ == "__main__":
    # Load .env file if exists
    try:
        from dotenv import load_dotenv
        env_path = project_root / ".env"
        if env_path.exists():
            load_dotenv(env_path)
            print(f"✓ Loaded .env from {env_path}")
        else:
            backend_env = project_root / "backend" / ".env"
            if backend_env.exists():
                load_dotenv(backend_env)
                print(f"✓ Loaded .env from {backend_env}")
    except ImportError:
        pass  # python-dotenv not installed, skip
    
    test_chatbot()

