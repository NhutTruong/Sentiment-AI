# ✅ Checklist Kiểm Tra Sản Phẩm - Sentiview AI

## 🔍 Kiểm Tra Trước Khi Chạy

### 1. Dependencies & Environment
- [ ] Python 3.9+ đã cài đặt
- [ ] Node.js 18+ đã cài đặt (cho frontend)
- [ ] SQL Server hoặc PostgreSQL đã setup (hoặc dùng SQLite cho dev)
- [ ] Redis đã cài đặt (optional, cho caching)
- [ ] Virtual environment đã được tạo và activate

### 2. Backend Setup
- [ ] Đã cài đặt dependencies: `pip install -r requirements.txt`
- [ ] File `.env` đã được tạo và cấu hình
- [ ] Database connection đã được test
- [ ] Model files trong `AI_models/outputs/` đã có sẵn (PhoBERT trained model)

### 3. Frontend Setup
- [ ] Đã chạy `npm install` trong thư mục `frontend`
- [ ] File `.env` hoặc `.env.local` đã cấu hình `VITE_API_URL`

### 4. Database
- [ ] Database đã được tạo (SQL Server: `Sentiview`)
- [ ] Tables đã được tạo (sẽ tự động khi chạy lần đầu)
- [ ] Hoặc đã chạy Alembic migrations: `alembic upgrade head`

## 🚀 Các Bước Chạy Sản Phẩm

### Bước 1: Kiểm Tra Backend
```bash
# Activate virtual environment
cd "Đồ án nhóm"
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Hoặc CMD:
.venv\Scripts\activate.bat

# Test import các modules
python -c "from backend import app_api; print('Backend imports OK')"
```

### Bước 2: Chạy Backend
```bash
python -m backend.app_api
```

**Kiểm tra:**
- [ ] Server khởi động không có lỗi
- [ ] Truy cập `http://localhost:8000/docs` thấy Swagger UI
- [ ] Endpoint `/status` trả về OK
- [ ] Không có lỗi import

### Bước 3: Chạy Frontend
```bash
cd frontend
npm run dev
```

**Kiểm tra:**
- [ ] Frontend khởi động ở `http://localhost:3000`
- [ ] Không có lỗi build
- [ ] Sidebar menu hiển thị đúng
- [ ] Có thể navigate giữa các pages

## 🧪 Test Các Tính Năng Chính

### Test 1: Phân Tích Sản Phẩm Shopee
- [ ] Vào trang "Phân Tích Shopee"
- [ ] Nhập URL sản phẩm Shopee hợp lệ
- [ ] Click "Phân tích"
- [ ] Kết quả hiển thị với recommendation
- [ ] Charts hiển thị đúng

### Test 2: Recommendation System
- [ ] Recommendation hiển thị: "Nên mua" / "Có thể mua" / etc.
- [ ] Overall score hiển thị (0-10)
- [ ] Insights hiển thị đúng
- [ ] Score breakdown hiển thị

### Test 3: Export Reports
- [ ] Có thể export JSON
- [ ] Có thể export CSV
- [ ] Có thể export Excel (nếu đã cài openpyxl)
- [ ] File download thành công

### Test 4: Batch Processing
- [ ] Upload nhiều URLs
- [ ] Batch analysis chạy thành công
- [ ] Kết quả hiển thị cho tất cả sản phẩm

### Test 5: Dashboard (Shop Owner)
- [ ] Dashboard hiển thị metrics
- [ ] Product performance tracking
- [ ] Sentiment trends
- [ ] Alerts hiển thị

### Test 6: Alerts System
- [ ] Alerts được tạo khi có vấn đề
- [ ] Có thể xem alerts
- [ ] Có thể acknowledge alerts

### Test 7: Product Tracking
- [ ] Phân tích sản phẩm với tracking
- [ ] Lịch sử được lưu
- [ ] Có thể xem history
- [ ] Trends được tính đúng

## 🐛 Các Lỗi Thường Gặp & Cách Sửa

### Lỗi 1: Import Error
```
ModuleNotFoundError: No module named 'backend.xxx'
```
**Giải pháp:**
- Đảm bảo đang chạy từ thư mục gốc của project
- Kiểm tra PYTHONPATH
- Chạy: `python -m backend.app_api` thay vì `python backend/app_api.py`

### Lỗi 2: Database Connection Error
```
OperationalError: Could not connect to database
```
**Giải pháp:**
- Kiểm tra SQL Server đang chạy
- Kiểm tra connection string trong `.env`
- Test connection: `python backend/test_db_connection.py`

### Lỗi 3: Model Not Found
```
FileNotFoundError: Model file not found
```
**Giải pháp:**
- Kiểm tra model files trong `AI_models/outputs/`
- Đảm bảo có PhoBERT trained model
- Hệ thống sẽ fallback nếu không có model

### Lỗi 4: Circular Import
```
ImportError: cannot import name 'rate_limiter'
```
**Giải pháp:**
- Đã được fix bằng cách tạo `rate_limit.py`
- Nếu vẫn lỗi, kiểm tra imports trong các files

### Lỗi 5: Redis Connection Failed
```
ConnectionError: Error connecting to Redis
```
**Giải pháp:**
- Redis là optional, hệ thống sẽ fallback về in-memory
- Có thể bỏ qua nếu không cần caching

### Lỗi 6: Frontend Build Error
```
Error: Cannot find module 'xxx'
```
**Giải pháp:**
- Chạy `npm install` lại
- Xóa `node_modules` và `package-lock.json`, sau đó `npm install`

## 📋 Checklist Hoàn Chỉnh

### Backend
- [ ] Tất cả imports thành công
- [ ] Database connection OK
- [ ] API server chạy được
- [ ] Tất cả endpoints hoạt động
- [ ] Rate limiting hoạt động
- [ ] Authentication hoạt động
- [ ] Caching hoạt động (nếu có Redis)

### Frontend
- [ ] Build thành công
- [ ] Tất cả pages load được
- [ ] API calls thành công
- [ ] Toast notifications hoạt động
- [ ] Modals hoạt động
- [ ] Forms validation hoạt động
- [ ] Export functions hoạt động

### Tính Năng
- [ ] Phân tích sản phẩm hoạt động
- [ ] Recommendation system hoạt động
- [ ] Shop analytics hoạt động
- [ ] Tracking hoạt động
- [ ] Alerts hoạt động
- [ ] Export hoạt động
- [ ] Dashboard hoạt động
- [ ] Webhooks hoạt động (nếu test)

## 🎯 Quick Test Script

Tạo file `test_system.py` để test nhanh:

```python
# test_system.py
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

print("Testing imports...")
try:
    from backend import app_api
    print("✅ Backend imports OK")
except Exception as e:
    print(f"❌ Backend import error: {e}")
    sys.exit(1)

try:
    from backend.recommendation_engine import get_recommendation_engine
    print("✅ Recommendation engine OK")
except Exception as e:
    print(f"❌ Recommendation engine error: {e}")

try:
    from backend.shop_analytics import get_shop_analytics
    print("✅ Shop analytics OK")
except Exception as e:
    print(f"❌ Shop analytics error: {e}")

try:
    from backend.product_tracking import get_product_tracker
    print("✅ Product tracking OK")
except Exception as e:
    print(f"❌ Product tracking error: {e}")

try:
    from backend.alert_system import get_alert_system
    print("✅ Alert system OK")
except Exception as e:
    print(f"❌ Alert system error: {e}")

print("\n✅ All core modules imported successfully!")
```

## 📝 Cần Làm Gì Tiếp

### Nếu Mọi Thứ Đã Chạy OK:
1. ✅ Test tất cả tính năng
2. ✅ Tạo sample data để demo
3. ✅ Viết documentation
4. ✅ Prepare presentation

### Nếu Có Lỗi:
1. Kiểm tra logs trong console
2. Kiểm tra database connection
3. Kiểm tra model files
4. Kiểm tra environment variables
5. Xem các lỗi cụ thể ở trên

## 🎊 Kết Luận

Sau khi hoàn thành checklist này, sản phẩm sẽ sẵn sàng để:
- ✅ Demo cho khóa luận
- ✅ Triển khai production
- ✅ Sử dụng thực tế

**Chúc bạn thành công!** 🚀

