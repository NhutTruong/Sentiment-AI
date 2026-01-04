# 🚀 Quick Start Guide - Sentiview AI

## ⚡ Khởi Động Nhanh

### 1. Kiểm Tra Hệ Thống
```bash
# Chạy test script
cd "Đồ án nhóm"
python backend/test_system.py
```

**Kết quả mong đợi:**
- ✅ Tất cả imports thành công
- ✅ Database connection OK
- ⚠️  Một số warnings có thể OK (Redis, optional modules)

### 2. Chạy Backend
```bash
# Activate virtual environment
.venv\Scripts\Activate.ps1  # PowerShell
# hoặc
.venv\Scripts\activate.bat  # CMD

# Chạy backend
python -m backend.app_api
```

**Kiểm tra:**
- Mở browser: `http://localhost:8000/docs`
- Xem Swagger UI
- Test endpoint `/status`

### 3. Chạy Frontend
```bash
# Terminal mới
cd frontend
npm install  # Nếu chưa install
npm run dev
```

**Kiểm tra:**
- Mở browser: `http://localhost:3000`
- Xem homepage
- Test navigation

## 🧪 Test Nhanh Tính Năng

### Test 1: Phân Tích Sản Phẩm
1. Vào trang "Phân Tích Shopee"
2. Nhập URL: `https://shopee.vn/product/...`
3. Click "Phân tích"
4. Xem kết quả với recommendation

### Test 2: Recommendation
1. Vào trang "Phân tích đơn lẻ"
2. Nhập text: "Sản phẩm này rất tốt, tôi rất hài lòng"
3. Click "Phân tích"
4. Xem verdict: "Đánh giá tốt" hoặc "Đánh giá chưa tốt"

### Test 3: Export
1. Sau khi phân tích, click "Export"
2. Chọn format: JSON, CSV, Excel
3. Download file

## ⚙️ Cấu Hình Cần Thiết

### File `.env` (Backend)
```bash
# Database
USE_SQL_SERVER=true
SQL_SERVER_HOST=DESKTOP-9O80VBB\SQLEXPRESS
SQL_SERVER_DB=Sentiview

# API Key (optional)
API_KEY=your-api-key-here

# Redis (optional, for caching)
REDIS_URL=redis://localhost:6379/0

# Chatbot (optional)
OPENAI_API_KEY=your-key
GEMINI_API_KEY=your-key
```

### File `.env` hoặc `.env.local` (Frontend)
```bash
VITE_API_URL=http://localhost:8000
```

## 📋 Checklist Trước Khi Demo

- [ ] Backend chạy không lỗi
- [ ] Frontend chạy không lỗi
- [ ] Database connection OK
- [ ] Có thể phân tích sản phẩm Shopee
- [ ] Recommendation hiển thị đúng
- [ ] Export hoạt động
- [ ] Dashboard hiển thị data (nếu có)
- [ ] Toast notifications hoạt động

## 🐛 Troubleshooting

### Backend không chạy
1. Kiểm tra Python version: `python --version` (cần 3.9+)
2. Kiểm tra dependencies: `pip list | grep fastapi`
3. Xem logs trong console

### Frontend không chạy
1. Kiểm tra Node version: `node --version` (cần 18+)
2. Xóa `node_modules` và chạy `npm install` lại
3. Kiểm tra `VITE_API_URL` trong `.env`

### Database lỗi
1. Kiểm tra SQL Server đang chạy
2. Test connection: `python backend/test_db_connection.py`
3. Kiểm tra connection string trong `.env`

### Model không load
1. Kiểm tra `AI_models/outputs/` có model files
2. Hệ thống sẽ fallback nếu không có model
3. Xem logs để biết model nào đang được dùng

## ✅ Sẵn Sàng!

Nếu tất cả test đều pass, sản phẩm đã sẵn sàng để:
- 🎓 Demo cho khóa luận
- 🚀 Triển khai production
- 💼 Sử dụng thực tế

**Chúc bạn thành công!** 🎉

