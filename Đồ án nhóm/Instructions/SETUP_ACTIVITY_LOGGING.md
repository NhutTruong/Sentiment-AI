# 🔧 Setup Activity Logging - Hướng Dẫn Chi Tiết

## ✅ Đảm Bảo Database Có Table ActivityLog

### Cách 1: Tự động (Khuyến nghị)

Server sẽ tự động tạo table khi khởi động nếu `INIT_DB=1` (mặc định).

### Cách 2: Chạy thủ công

```python
# Trong Python shell hoặc script
from backend.db import init_db
from backend.models import ActivityLog  # Quan trọng: import để register với Base

init_db()
print("✅ ActivityLog table đã được tạo!")
```

### Cách 3: Dùng Alembic (Production)

```bash
# Tạo migration
alembic revision --autogenerate -m "Add activity_logs table"

# Apply migration
alembic upgrade head
```

## 🧪 Test Flow Đăng Ký & Đăng Nhập

### ⚡ Cách Nhanh Nhất: Dùng Test Script

**Bước 1: Start server (Terminal 1)**
```bash
python -m backend.app_api
```

**Bước 2: Chạy test script (Terminal 2)**
```bash
python -m backend.test_auth_flow
```

Script sẽ tự động:
- ✅ Kiểm tra server có đang chạy không
- ✅ Test đăng ký user
- ✅ Test đăng nhập
- ✅ Test activity logging
- ✅ Kiểm tra database

---

### 📝 Test Thủ Công

### Bước 1: Đảm bảo server đang chạy

```bash
python -m backend.app_api
```

### Bước 2: Test đăng ký

```bash
# Dùng curl hoặc Postman
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "test123456"
  }'
```

**Lưu ý:** Password phải:
- Tối thiểu 6 ký tự
- Tối đa 72 bytes (khoảng 72 ký tự ASCII hoặc ít hơn nếu có ký tự đặc biệt)

### Bước 3: Test đăng nhập

```bash
curl -X POST "http://localhost:8000/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=test123456"
```

Response sẽ có `access_token`.

### Bước 4: Test activity logging

```bash
# Lấy token từ bước 3, sau đó:
TOKEN="your_access_token_here"

# Gọi một API với token
curl -X GET "http://localhost:8000/sentiment?text=test" \
  -H "Authorization: Bearer $TOKEN"

# Xem activities
curl -X GET "http://localhost:8000/activities/me" \
  -H "Authorization: Bearer $TOKEN"
```

## 🔍 Kiểm Tra Database

### SQL Server / PostgreSQL

```sql
-- Kiểm tra table có tồn tại
SELECT * FROM activity_logs LIMIT 10;

-- Xem activities của user
SELECT * FROM activity_logs 
WHERE user_id = 1 
ORDER BY created_at DESC;

-- Đếm activities theo type
SELECT activity_type, COUNT(*) 
FROM activity_logs 
GROUP BY activity_type;
```

### SQLite

```bash
sqlite3 backend/dev.db
.tables  # Xem tất cả tables
SELECT * FROM activity_logs LIMIT 10;
```

## 🐛 Troubleshooting

### 1. Table ActivityLog không tồn tại

**Giải pháp:**
```python
from backend.db import init_db
from backend.models import ActivityLog
init_db()
```

### 2. Activities không được log

**Kiểm tra:**
- User đã đăng nhập chưa? (có token trong header)
- Endpoint có bị exclude không? (xem `EXCLUDED_PATHS` trong `activity_middleware.py`)
- Middleware có được add không? (xem `app_api.py`)

**Debug:**
```python
# Thêm log trong activity_middleware.py
logger.info(f"User: {user}, Path: {request.url.path}, Should log: {should_log_activity(request.url.path)}")
```

### 3. Lỗi password quá dài

**Giải pháp:**
- Password đã được truncate tự động
- Nếu vẫn lỗi, kiểm tra validation trong `schemas.py`
- Đảm bảo password < 72 bytes

### 4. Lỗi import ActivityLog

**Giải pháp:**
```python
# Đảm bảo import trong db.py hoặc app_api.py
from backend.models import ActivityLog
```

## ✅ Checklist

- [ ] Database đã có table `activity_logs`
- [ ] Có thể đăng ký user mới
- [ ] Có thể đăng nhập và nhận token
- [ ] Activities được log khi đã đăng nhập
- [ ] Có thể xem activities qua API `/activities/me`
- [ ] Activities không được log khi chưa đăng nhập

## 📝 Test Script

Chạy script test tự động:

```bash
python -m backend.test_auth_flow
```

Script sẽ:
1. Test đăng ký
2. Test đăng nhập
3. Test activity logging
4. Kiểm tra database

---

**Nếu vẫn gặp vấn đề, hãy kiểm tra logs trong console hoặc file log!**

