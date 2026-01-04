# 🧪 Test Guide: Reply Generator với PhoBERT

## 📋 Tổng Quan

Hệ thống reply generator đã được cập nhật để:
- ❌ **Không sử dụng** model GPT-2 nặng (`VietAI/gpt2-vietnamese`)
- ✅ **Sử dụng** PhoBERT model đã train sẵn để phân tích sentiment
- ✅ **Tạo phản hồi** dựa trên sentiment analysis từ PhoBERT

## 🔄 Cách Hoạt Động

### Flow Chart:
```
Input Text
    ↓
PhoBERT Sentiment Analysis
    ↓
Sentiment Label + Score
    ↓
_generate_fallback_reply_with_sentiment()
    ↓
Phản hồi phù hợp với sentiment
```

### Logic Phản Hồi:

1. **Negative Sentiment (score < 0.5)**:
   - Score < 0.3: Phản hồi xin lỗi mạnh mẽ, cam kết xử lý ngay
   - Score 0.3-0.5: Phản hồi xin lỗi, cam kết cải thiện

2. **Positive Sentiment (score >= 0.5)**:
   - Score > 0.7: Phản hồi cảm ơn nhiệt tình, cam kết tiếp tục nỗ lực
   - Score 0.5-0.7: Phản hồi cảm ơn, cam kết cải thiện

3. **Fallback**: Nếu PhoBERT không hoạt động, dùng rule-based keyword matching

## 🧪 Test Cases

### Test Case 1: Negative Feedback (Rất tiêu cực)
```python
Input: "Sản phẩm này rất tệ, chất lượng kém"
Expected Sentiment: Negative (score < 0.3)
Expected Reply: "Chúng tôi rất xin lỗi vì trải nghiệm không tốt của bạn. Chúng tôi sẽ xử lý vấn đề này ngay lập tức và liên hệ với bạn sớm nhất. Cảm ơn bạn đã phản hồi."
```

### Test Case 2: Negative Feedback (Trung bình)
```python
Input: "Dịch vụ này không tốt lắm"
Expected Sentiment: Negative (score 0.3-0.5)
Expected Reply: "Chúng tôi xin lỗi vì sự bất tiện này. Chúng tôi sẽ xem xét và cải thiện dịch vụ. Cảm ơn bạn đã góp ý."
```

### Test Case 3: Positive Feedback (Rất tích cực)
```python
Input: "Sản phẩm này rất tốt, tôi rất hài lòng"
Expected Sentiment: Positive (score > 0.7)
Expected Reply: "Cảm ơn bạn rất nhiều vì đánh giá tích cực! Chúng tôi rất vui khi được phục vụ bạn và sẽ tiếp tục nỗ lực để mang lại trải nghiệm tốt nhất."
```

### Test Case 4: Positive Feedback (Trung bình)
```python
Input: "Cảm ơn bạn, dịch vụ tốt"
Expected Sentiment: Positive (score 0.5-0.7)
Expected Reply: "Cảm ơn bạn đã góp ý. Chúng tôi sẽ tiếp tục cải thiện để phục vụ bạn tốt hơn."
```

### Test Case 5: Neutral Inquiry
```python
Input: "Tôi muốn biết thêm thông tin về sản phẩm"
Expected Sentiment: Neutral
Expected Reply: "Cảm ơn bạn đã góp ý. Chúng tôi sẽ xem xét và phản hồi sớm nhất có thể."
```

### Test Case 6: Empty Input
```python
Input: ""
Expected Reply: "Cảm ơn bạn đã góp ý, chúng tôi sẽ cải thiện dịch vụ."
```

## 🚀 Cách Chạy Test

### Option 1: Sử dụng script test
```bash
cd "Đồ án nhóm"
python test_reply_generator.py
```

### Option 2: Test trực tiếp trong Python
```python
from backend.ai_utils import generate_reply, load_reply_generator

# Test load_reply_generator
result = load_reply_generator()
print(f"load_reply_generator() returns: {result}")  # Should be None

# Test generate_reply
test_text = "Sản phẩm này rất tệ"
reply = generate_reply(test_text)
print(f"Input: {test_text}")
print(f"Reply: {reply}")
```

### Option 3: Test qua API
```bash
curl -X POST "http://localhost:8000/reply" \
  -H "Content-Type: application/json" \
  -d '{"text": "Sản phẩm này rất tệ"}'
```

## ✅ Kết Quả Mong Đợi

1. ✅ `load_reply_generator()` luôn return `None` (model disabled)
2. ✅ `generate_reply()` sử dụng PhoBERT để phân tích sentiment
3. ✅ Phản hồi phù hợp với sentiment của input
4. ✅ Không có lỗi `TypeError: 'NoneType' object is not callable`
5. ✅ Không load model GPT-2 nặng

## 🔍 Kiểm Tra

### Kiểm tra model không được load:
```python
from backend.ai_utils import _reply
print(f"_reply variable: {_reply}")  # Should be None
```

### Kiểm tra status endpoint:
```bash
curl http://localhost:8000/status
# Should show: "reply_loaded": false
```

## 📝 Lưu Ý

- Hệ thống sẽ tự động fallback về rule-based nếu PhoBERT không hoạt động
- PhoBERT model cần được load trước khi sử dụng (lazy loading)
- Response time nhanh hơn vì không cần load model GPT-2 nặng
- Tập trung vào PhoBERT model đã train sẵn của bạn

