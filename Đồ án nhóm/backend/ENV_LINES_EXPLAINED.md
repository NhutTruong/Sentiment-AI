# Giải thích các dòng trong file .env

## Dòng 23-24: Các API Keys khác (Optional)

Nếu bạn đang xem file `.env` và thấy dòng 23-24, đây thường là các API keys cho các chatbot providers khác:

### Dòng 23: Google Gemini API Key (Optional)
```bash
# GEMINI_API_KEY=your-gemini-api-key-here
```
hoặc
```bash
GEMINI_API_KEY=your-gemini-api-key-here
```

**Giải thích:**
- Đây là API key cho Google Gemini (một alternative cho OpenAI)
- **Miễn phí** với giới hạn rate
- Chỉ cần điền nếu bạn muốn dùng Gemini thay vì OpenAI

**Cách lấy:**
1. Truy cập: https://makersuite.google.com/app/apikey
2. Đăng nhập bằng Google account
3. Click "Create API Key"
4. Copy key và paste vào đây

**Nếu không dùng:** Để trống hoặc comment (thêm `#` ở đầu)

---

### Dòng 24: Hugging Face Token (Optional)
```bash
# HF_TOKEN=your-huggingface-token-here
```
hoặc
```bash
HF_TOKEN=your-huggingface-token-here
```

**Giải thích:**
- Đây là token cho Hugging Face Inference API
- **Hoàn toàn miễn phí** cho inference
- Chỉ cần điền nếu bạn muốn dùng Hugging Face

**Cách lấy:**
1. Truy cập: https://huggingface.co/settings/tokens
2. Đăng nhập/Đăng ký
3. Click "New token"
4. Chọn quyền "Read"
5. Copy token và paste vào đây

**Nếu không dùng:** Để trống hoặc comment (thêm `#` ở đầu)

---

## Cấu hình đầy đủ cho Chatbot

### Option 1: Chỉ dùng OpenAI (Khuyến nghị)
```bash
# Dòng ~20-22
OPENAI_API_KEY=sk-proj-your-openai-api-key-here
CHATBOT_PROVIDER=openai

# Dòng 23-24 - Comment hoặc để trống
# GEMINI_API_KEY=
# HF_TOKEN=
```

### Option 2: Dùng Gemini (Miễn phí)
```bash
# Dòng ~20-22 - Comment hoặc để trống
# OPENAI_API_KEY=
CHATBOT_PROVIDER=gemini

# Dòng 23 - Điền Gemini key
GEMINI_API_KEY=your-gemini-api-key-here

# Dòng 24 - Comment hoặc để trống
# HF_TOKEN=
```

### Option 3: Dùng Hugging Face (Miễn phí)
```bash
# Dòng ~20-22 - Comment hoặc để trống
# OPENAI_API_KEY=
CHATBOT_PROVIDER=huggingface

# Dòng 23 - Comment hoặc để trống
# GEMINI_API_KEY=

# Dòng 24 - Điền Hugging Face token
HF_TOKEN=your-huggingface-token-here
```

### Option 4: Không dùng API (Fallback mode)
```bash
# Tất cả đều comment hoặc để trống
# OPENAI_API_KEY=
# CHATBOT_PROVIDER=fallback
# GEMINI_API_KEY=
# HF_TOKEN=
```

Chatbot sẽ tự động dùng rule-based responses (vẫn hoạt động tốt cho các câu hỏi thường gặp).

---

## Lưu ý quan trọng

1. **Chỉ cần 1 provider**: Bạn không cần điền tất cả, chỉ cần 1 là đủ
2. **Ưu tiên**: Hệ thống sẽ ưu tiên provider được set trong `CHATBOT_PROVIDER`
3. **Auto-fallback**: Nếu provider chính fail, hệ thống tự động thử các provider khác
4. **Bảo mật**: KHÔNG commit file `.env` lên Git

---

## Test sau khi cấu hình

```bash
# Test chatbot
python backend/test_chatbot.py

# Hoặc test qua API
curl http://localhost:8000/chatbot/test
```

---

## Cần hỗ trợ?

Xem thêm:
- `QUICK_START_CHATBOT.md` - Hướng dẫn nhanh 5 phút
- `CHATBOT_SETUP.md` - Hướng dẫn chi tiết đầy đủ

