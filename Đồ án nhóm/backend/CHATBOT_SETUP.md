# Hướng dẫn Cấu hình Chatbot API Keys

Chatbot của Sentiview hỗ trợ nhiều AI providers để hoạt động như ChatGPT. Bạn có thể chọn một trong các options sau:

## 🚀 Option 1: OpenAI GPT (Khuyến nghị - Giống ChatGPT nhất)

### Bước 1: Lấy OpenAI API Key

1. **Truy cập**: https://platform.openai.com/
2. **Đăng ký/Đăng nhập** tài khoản OpenAI
3. **Vào mục API Keys**:
   - Click vào profile (góc phải trên)
   - Chọn "View API keys"
   - Hoặc truy cập trực tiếp: https://platform.openai.com/api-keys
4. **Tạo API Key mới**:
   - Click "Create new secret key"
   - Đặt tên cho key (ví dụ: "Sentiview Chatbot")
   - **Lưu key ngay lập tức** - bạn sẽ không thể xem lại sau này!
   - Key có dạng: `sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

### Bước 2: Cấu hình trong Project

#### Cách 1: Environment Variables (Khuyến nghị)

Tạo file `.env` trong thư mục `backend/` hoặc root project:

```bash
# OpenAI API Key
OPENAI_API_KEY=sk-proj-your-api-key-here

# Chọn provider (mặc định: openai)
CHATBOT_PROVIDER=openai
```

#### Cách 2: System Environment Variables

**Windows (PowerShell)**:
```powershell
$env:OPENAI_API_KEY="sk-proj-your-api-key-here"
$env:CHATBOT_PROVIDER="openai"
```

**Windows (CMD)**:
```cmd
set OPENAI_API_KEY=sk-proj-your-api-key-here
set CHATBOT_PROVIDER=openai
```

**Linux/Mac**:
```bash
export OPENAI_API_KEY="sk-proj-your-api-key-here"
export CHATBOT_PROVIDER="openai"
```

### Bước 3: Cài đặt Package (nếu chưa có)

```bash
pip install openai
```

### Bước 4: Kiểm tra

1. Khởi động server: `python -m backend.app_api`
2. Test endpoint: `GET http://localhost:8000/chatbot/test`
3. Hoặc test qua Swagger UI: `http://localhost:8000/docs`

### 💰 Chi phí OpenAI

- **GPT-3.5-turbo**: ~$0.0015 per 1K tokens (rất rẻ)
- **GPT-4**: ~$0.03 per 1K tokens (đắt hơn nhưng mạnh hơn)
- OpenAI cung cấp **$5 credit miễn phí** cho tài khoản mới

**Lưu ý**: 
- Mỗi request chat sử dụng khoảng 500-1000 tokens
- Với $5 credit, bạn có thể chat hàng nghìn lần
- Có thể set giới hạn spending trong OpenAI dashboard

---

## 🔄 Option 2: Google Gemini (Miễn phí với giới hạn)

### Bước 1: Lấy Gemini API Key

1. **Truy cập**: https://makersuite.google.com/app/apikey
2. **Đăng nhập** bằng Google account
3. **Tạo API Key**:
   - Click "Create API Key"
   - Chọn project hoặc tạo mới
   - Copy API key

### Bước 2: Cấu hình

Thêm vào `.env`:
```bash
GEMINI_API_KEY=your-gemini-api-key-here
CHATBOT_PROVIDER=gemini
```

### Bước 3: Cài đặt Package

```bash
pip install google-generativeai
```

### 💰 Chi phí Gemini

- **Miễn phí** với giới hạn: 60 requests/phút
- Phù hợp cho testing và sử dụng cá nhân

---

## 🤗 Option 3: Hugging Face (Miễn phí)

### Bước 1: Lấy Hugging Face Token

1. **Truy cập**: https://huggingface.co/
2. **Đăng ký/Đăng nhập**
3. **Vào Settings** → **Access Tokens**
4. **Tạo token mới** với quyền "Read"
5. Copy token

### Bước 2: Cấu hình

Thêm vào `.env`:
```bash
HF_TOKEN=your-huggingface-token-here
CHATBOT_PROVIDER=huggingface
```

### 💰 Chi phí Hugging Face

- **Hoàn toàn miễn phí** cho inference API
- Có giới hạn rate limit

---

## 📝 File .env Mẫu

Tạo file `backend/.env` hoặc `.env` ở root:

```bash
# ============================================
# CHATBOT CONFIGURATION
# ============================================

# Chọn provider: openai, gemini, huggingface, hoặc để trống để dùng fallback
CHATBOT_PROVIDER=openai

# OpenAI API Key (Option 1 - Khuyến nghị)
OPENAI_API_KEY=sk-proj-your-openai-api-key-here

# Google Gemini API Key (Option 2)
# GEMINI_API_KEY=your-gemini-api-key-here

# Hugging Face Token (Option 3)
# HF_TOKEN=your-huggingface-token-here

# ============================================
# REDIS CONFIGURATION (cho caching)
# ============================================
REDIS_URL=redis://localhost:6379/0

# ============================================
# OTHER CONFIGURATIONS
# ============================================
LOG_LEVEL=INFO
```

---

## 🧪 Test Chatbot

### Test qua API

```bash
# Test endpoint
curl http://localhost:8000/chatbot/test

# Chat với chatbot
curl -X POST http://localhost:8000/rag/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Xin chào, bạn là ai?",
    "conversation_history": [],
    "top_k": 3
  }'
```

### Test qua Swagger UI

1. Khởi động server: `python -m backend.app_api`
2. Truy cập: http://localhost:8000/docs
3. Tìm endpoint `/rag/chat`
4. Click "Try it out"
5. Nhập query và test

### Test qua Frontend

1. Đảm bảo API keys đã được cấu hình
2. Khởi động backend: `python -m backend.app_api`
3. Khởi động frontend (nếu có)
4. Truy cập trang Chatbot và thử chat

---

## 🔧 Troubleshooting

### Lỗi: "OpenAI API error"

**Nguyên nhân**:
- API key không đúng
- Hết credit/quota
- Network issue

**Giải pháp**:
1. Kiểm tra API key trong `.env`
2. Kiểm tra credit trong OpenAI dashboard
3. Thử lại sau vài phút
4. Chatbot sẽ tự động fallback sang rule-based responses

### Lỗi: "Module not found: openai"

**Giải pháp**:
```bash
pip install openai
```

### Chatbot không trả lời hoặc trả lời chậm

**Nguyên nhân**:
- API provider đang bận
- Network chậm
- Rate limit

**Giải pháp**:
1. Kiểm tra logs trong console
2. Thử lại sau vài giây
3. Chatbot sẽ tự động fallback nếu API fail

### Muốn dùng fallback (không cần API key)

**Giải pháp**:
- Không set bất kỳ API key nào
- Hoặc set `CHATBOT_PROVIDER=fallback`
- Chatbot sẽ dùng rule-based responses (vẫn hoạt động tốt cho các câu hỏi thường gặp)

---

## 📊 So sánh các Providers

| Provider | Chi phí | Chất lượng | Tốc độ | Khuyến nghị |
|----------|---------|------------|--------|-------------|
| **OpenAI GPT-3.5** | ~$0.0015/1K tokens | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ✅ **Tốt nhất** |
| **OpenAI GPT-4** | ~$0.03/1K tokens | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ✅ Cho tasks phức tạp |
| **Google Gemini** | Miễn phí | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ✅ Cho testing |
| **Hugging Face** | Miễn phí | ⭐⭐⭐ | ⭐⭐⭐ | ✅ Cho development |
| **Fallback** | Miễn phí | ⭐⭐ | ⭐⭐⭐⭐⭐ | ✅ Backup option |

---

## 🎯 Khuyến nghị

1. **Cho Production**: Dùng **OpenAI GPT-3.5-turbo** (rẻ, nhanh, chất lượng cao)
2. **Cho Testing**: Dùng **Google Gemini** (miễn phí)
3. **Cho Development**: Dùng **Fallback** hoặc **Hugging Face** (miễn phí)

---

## 📚 Tài liệu tham khảo

- OpenAI API Docs: https://platform.openai.com/docs
- Google Gemini Docs: https://ai.google.dev/docs
- Hugging Face Docs: https://huggingface.co/docs/api-inference

---

## ✅ Checklist

- [ ] Đã tạo tài khoản OpenAI/Gemini/HuggingFace
- [ ] Đã lấy API key/token
- [ ] Đã thêm vào file `.env`
- [ ] Đã cài đặt package cần thiết (`pip install openai` hoặc `pip install google-generativeai`)
- [ ] Đã khởi động lại server
- [ ] Đã test qua `/chatbot/test` endpoint
- [ ] Chatbot hoạt động bình thường

---

**Lưu ý bảo mật**: 
- ⚠️ **KHÔNG** commit file `.env` lên Git
- ⚠️ **KHÔNG** chia sẻ API keys công khai
- ✅ Thêm `.env` vào `.gitignore`
- ✅ Sử dụng environment variables trong production

