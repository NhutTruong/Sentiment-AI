# 🤖 Hướng Dẫn Cấu Hình Chatbot

Chatbot của Sentiview hỗ trợ nhiều API providers. Bạn có thể chọn một trong các tùy chọn sau:

## 📋 Các API Providers Hỗ Trợ

### 1. OpenAI GPT (Khuyến nghị)
- **Ưu điểm**: Chất lượng cao, hỗ trợ tiếng Việt tốt
- **Nhược điểm**: Cần trả phí (có free tier)
- **Cách cấu hình**:
  ```bash
  export OPENAI_API_KEY="sk-your-api-key-here"
  export CHATBOT_PROVIDER="openai"
  ```
- **Cài đặt package**:
  ```bash
  pip install openai
  ```

### 2. Hugging Face Inference API
- **Ưu điểm**: Miễn phí, nhiều model tiếng Việt
- **Nhược điểm**: Có thể chậm hơn, cần API key
- **Cách cấu hình**:
  ```bash
  export HUGGINGFACE_API_KEY="hf_your-api-key-here"
  export CHATBOT_PROVIDER="huggingface"
  ```
- **Lấy API key**: https://huggingface.co/settings/tokens

### 3. Google Gemini
- **Ưu điểm**: Miễn phí (có giới hạn), hỗ trợ tiếng Việt tốt
- **Nhược điểm**: Cần API key
- **Cách cấu hình**:
  ```bash
  export GEMINI_API_KEY="your-api-key-here"
  export CHATBOT_PROVIDER="gemini"
  ```
- **Cài đặt package**:
  ```bash
  pip install google-generativeai
  ```
- **Lấy API key**: https://makersuite.google.com/app/apikey

### 4. Fallback (Local Models)
- **Ưu điểm**: Không cần API key, hoàn toàn miễn phí
- **Nhược điểm**: Chất lượng thấp hơn, chỉ có rule-based responses
- **Cách sử dụng**: Không cần cấu hình gì, tự động fallback nếu không có API key

## 🚀 Cách Sử Dụng

### Bước 1: Chọn Provider
Chọn một trong các providers trên và lấy API key tương ứng.

### Bước 2: Cấu hình Environment Variables
Tạo file `.env` trong thư mục backend hoặc set environment variables:

```bash
# Chọn một trong các options sau:

# Option 1: OpenAI
OPENAI_API_KEY=sk-your-key
CHATBOT_PROVIDER=openai

# Option 2: Hugging Face
HUGGINGFACE_API_KEY=hf_your-key
CHATBOT_PROVIDER=huggingface

# Option 3: Gemini
GEMINI_API_KEY=your-key
CHATBOT_PROVIDER=gemini

# Option 4: Không cấu hình (sẽ dùng fallback)
```

### Bước 3: Cài đặt Package (nếu cần)
```bash
# Cho OpenAI
pip install openai

# Cho Gemini
pip install google-generativeai

# Hugging Face không cần package riêng (dùng requests)
```

### Bước 4: Restart Server
```bash
python -m backend.app_api
```

## 💡 Lưu Ý

1. **Fallback tự động**: Nếu API key không hợp lệ hoặc không có, hệ thống sẽ tự động chuyển sang fallback mode
2. **Conversation History**: Chatbot nhớ được lịch sử hội thoại (tối đa 10 tin nhắn gần nhất)
3. **Tiếng Việt**: Tất cả providers đều hỗ trợ tiếng Việt tốt
4. **Rate Limiting**: Mỗi provider có giới hạn riêng, hãy kiểm tra documentation

## 🔧 Troubleshooting

### Chatbot không trả lời
- Kiểm tra API key có đúng không
- Kiểm tra network connection
- Xem logs trong console để biết lỗi cụ thể

### Lỗi "Module not found"
- Cài đặt package tương ứng: `pip install openai` hoặc `pip install google-generativeai`

### Response chậm
- Hugging Face API có thể chậm hơn, hãy thử OpenAI hoặc Gemini
- Kiểm tra network connection

## 📝 Ví Dụ Sử Dụng

Sau khi cấu hình, chatbot sẽ tự động hoạt động. Bạn có thể:
- Hỏi về cách sử dụng hệ thống
- Yêu cầu phân tích cảm xúc
- Tìm kiếm thông tin về khiếu nại
- Hỏi về các tính năng của Sentiview

