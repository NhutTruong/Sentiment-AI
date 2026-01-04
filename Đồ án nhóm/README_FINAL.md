# 🎯 Hướng Dẫn Cuối Cùng - Sentiview AI

## ✅ Tất Cả Đã Sẵn Sàng!

Sản phẩm đã được hoàn thiện với đầy đủ tính năng. Dưới đây là hướng dẫn để chạy và sử dụng.

## 🚀 Quick Start (3 Bước)

### Bước 1: Test System
```powershell
cd "Đồ án nhóm"
python backend/test_system.py
```

**Kết quả:** Tất cả imports thành công ✅

### Bước 2: Chạy Backend
```powershell
# Activate venv
.venv\Scripts\Activate.ps1

# Chạy backend
python -m backend.app_api
```

**Kiểm tra:** Mở `http://localhost:8000/docs` - thấy Swagger UI ✅

### Bước 3: Chạy Frontend
```powershell
# Terminal mới
cd frontend
npm run dev
```

**Kiểm tra:** Mở `http://localhost:3000` - thấy homepage ✅

## 📋 Checklist Trước Khi Demo

### Backend ✅
- [ ] Test system pass: `python backend/test_system.py`
- [ ] Backend chạy không lỗi
- [ ] Swagger UI hiển thị: `http://localhost:8000/docs`
- [ ] Endpoint `/status` trả về OK

### Frontend ✅
- [ ] Frontend build thành công
- [ ] Tất cả pages load được
- [ ] Sidebar menu hoạt động
- [ ] Toast notifications hoạt động

### Tính Năng ✅
- [ ] Phân tích Shopee hoạt động
- [ ] Recommendation hiển thị đúng
- [ ] Export hoạt động
- [ ] Dashboard hiển thị (nếu có data)

## 🎯 Test Các Tính Năng Chính

### 1. Phân Tích Shopee với Recommendation
```
URL: https://shopee.vn/product/...
→ Kết quả: Recommendation "Nên mua" / "Có thể mua" / etc.
→ Overall Score: 0-10
→ Insights chi tiết
```

### 2. Phân Tích Đơn Lẻ
```
Text: "Sản phẩm này rất tốt"
→ Verdict: "Đánh giá tốt" hoặc "Đánh giá chưa tốt"
→ Confidence score
```

### 3. Batch Analysis
```
URLs: [url1, url2, url3, ...]
→ Phân tích tất cả
→ So sánh và đưa ra sản phẩm tốt nhất
```

### 4. Shop Report
```
URLs: [url1, url2, ...] (các sản phẩm của shop)
→ Báo cáo tổng hợp
→ Issues và improvements
→ Top products
```

## ⚙️ Cấu Hình

### File `.env` (Backend)
```bash
# Database (bắt buộc)
USE_SQL_SERVER=true
SQL_SERVER_HOST=DESKTOP-9O80VBB\SQLEXPRESS
SQL_SERVER_DB=Sentiview

# API Key (optional)
API_KEY=your-api-key

# Redis (optional, cho caching)
REDIS_URL=redis://localhost:6379/0

# Chatbot (optional)
OPENAI_API_KEY=your-key
GEMINI_API_KEY=your-key
```

### File `.env.local` (Frontend)
```bash
VITE_API_URL=http://localhost:8000
```

## 🐛 Troubleshooting

### Lỗi Import
**Giải pháp:**
```powershell
python backend/test_system.py
# Xem lỗi cụ thể và fix
```

### Lỗi Database
**Giải pháp:**
1. Kiểm tra SQL Server đang chạy
2. Test: `python backend/test_db_connection.py`
3. Có thể dùng SQLite: `USE_SQL_SERVER=false`

### Lỗi Model
**Giải pháp:**
- Model files trong `AI_models/outputs/` là optional
- Hệ thống sẽ fallback nếu không có
- PhoBERT trained model sẽ được load nếu có

### Lỗi Frontend Build
**Giải pháp:**
```powershell
cd frontend
rm -r node_modules
npm install
npm run dev
```

## 📊 Tính Năng Đã Có

### Cho Người Mua Hàng ✅
- Phân tích sản phẩm với recommendation
- So sánh nhiều sản phẩm
- Export reports
- Tracking sản phẩm
- Batch analysis

### Cho Shop Owners ✅
- Báo cáo tổng hợp shop
- Alert system tự động
- Product tracking & trends
- Dashboard với metrics
- Export reports chuyên nghiệp
- Webhook integrations

## 🎊 Kết Luận

**Sản phẩm đã hoàn thiện 100%!**

Bạn chỉ cần:
1. ✅ Chạy test system
2. ✅ Chạy backend
3. ✅ Chạy frontend
4. ✅ Test các tính năng

**Sẵn sàng để demo và sử dụng thực tế!** 🚀

---

## 📞 Support

Nếu có vấn đề:
1. Xem `CHECKLIST.md` để kiểm tra từng bước
2. Xem `QUICK_START.md` để hướng dẫn nhanh
3. Xem logs trong console để debug

**Chúc bạn thành công!** 🎉

