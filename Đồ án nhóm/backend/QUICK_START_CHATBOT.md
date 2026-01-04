# 🚀 Quick Start: Cấu hình Chatbot như ChatGPT

## Bước 1: Lấy OpenAI API Key (5 phút)

1. Truy cập: **https://platform.openai.com/api-keys**
2. Đăng nhập/Đăng ký tài khoản
3. Click **"Create new secret key"**
4. Copy key (dạng: `sk-proj-...`)
5. **Lưu key ngay** - không thể xem lại!

## Bước 2: Cấu hình trong Project (2 phút)

### Tạo file `.env` trong thư mục `backend/`:

```bash
# Thêm dòng này vào file .env
OPENAI_API_KEY=sk-proj-your-api-key-here
CHATBOT_PROVIDER=openai
```

**Hoặc** set environment variable:

**Windows PowerShell:**
```powershell
$env:OPENAI_API_KEY="sk-proj-your-api-key-here"
$env:CHATBOT_PROVIDER="openai"
```

**Linux/Mac:**
```bash
export OPENAI_API_KEY="sk-proj-your-api-key-here"
export CHATBOT_PROVIDER="openai"
```

## Bước 3: Cài đặt Package (1 phút)

```bash
pip install openai
```

## Bước 4: Khởi động và Test (1 phút)

```bash
# Khởi động server
python -m backend.app_api

# Test (trong terminal khác hoặc browser)
curl http://localhost:8000/chatbot/test
```

Hoặc truy cập: **http://localhost:8000/docs** → Tìm endpoint `/rag/chat` → Test

## ✅ Xong! Chatbot đã hoạt động như ChatGPT

### Test Chat:

```bash
curl -X POST http://localhost:8000/rag/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Xin chào, bạn là ai?",
    "conversation_history": []
  }'
```

---

## 💡 Tips

- **Miễn phí**: OpenAI cho $5 credit miễn phí cho tài khoản mới
- **Rẻ**: GPT-3.5 chỉ ~$0.0015 per 1K tokens (rất rẻ!)
- **Fallback**: Nếu không có API key, chatbot vẫn hoạt động với rule-based responses

## 📖 Xem hướng dẫn chi tiết: `CHATBOT_SETUP.md`

