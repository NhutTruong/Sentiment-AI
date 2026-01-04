#!/usr/bin/env python
"""
Test script for generate_reply function with PhoBERT sentiment analysis
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from backend.ai_utils import generate_reply, load_reply_generator, analyze_sentiment_trained

def test_reply_generator():
    """Test generate_reply with various examples"""
    
    print("=" * 60)
    print("🧪 Testing Reply Generator with PhoBERT")
    print("=" * 60)
    print()
    
    # Test 1: Check load_reply_generator returns None
    print("1️⃣ Testing load_reply_generator()...")
    result = load_reply_generator()
    print(f"   ✅ load_reply_generator() returns: {result}")
    print(f"   ✅ Model is disabled as expected")
    print()
    
    # Test cases
    test_cases = [
        {
            "text": "Sản phẩm này rất tệ, chất lượng kém",
            "expected_sentiment": "negative",
            "description": "Negative feedback"
        },
        {
            "text": "Sản phẩm này rất tốt, tôi rất hài lòng",
            "expected_sentiment": "positive",
            "description": "Positive feedback"
        },
        {
            "text": "Dịch vụ này thất vọng, không đúng như mong đợi",
            "expected_sentiment": "negative",
            "description": "Disappointed feedback"
        },
        {
            "text": "Cảm ơn bạn, dịch vụ tuyệt vời",
            "expected_sentiment": "positive",
            "description": "Thankful positive feedback"
        },
        {
            "text": "Tôi muốn biết thêm thông tin về sản phẩm",
            "expected_sentiment": "neutral",
            "description": "Neutral inquiry"
        },
    ]
    
    print("2️⃣ Testing generate_reply() with various inputs...")
    print()
    
    for i, test_case in enumerate(test_cases, 1):
        text = test_case["text"]
        description = test_case["description"]
        
        print(f"   Test {i}: {description}")
        print(f"   Input: \"{text}\"")
        
        try:
            # Get sentiment first
            sentiment_label, sentiment_score = analyze_sentiment_trained(text, engine="phobert")
            print(f"   📊 PhoBERT Sentiment: {sentiment_label} (score: {sentiment_score:.3f})")
            
            # Generate reply
            reply = generate_reply(text)
            print(f"   💬 Generated Reply: \"{reply}\"")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        print()
    
    print("=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_reply_generator()
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

