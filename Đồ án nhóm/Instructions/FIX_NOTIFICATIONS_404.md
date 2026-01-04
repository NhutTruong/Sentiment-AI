# 🔧 Fix: Notifications Endpoints 404 Error

## Vấn Đề
Endpoints `/notifications` trả về 404 Not Found

## Nguyên Nhân Có Thể

1. **Router chưa được đăng ký** - Exception khi import
2. **Database tables chưa được tạo** - Models mới chưa có tables
3. **Server chưa được restart** - Code mới chưa được load

## Giải Pháp

### Bước 1: Kiểm Tra Router

Chạy script test:
```bash
cd "Đồ án nhóm/backend"
python test_notifications_router.py
```

Nếu có lỗi, sẽ hiển thị chi tiết.

### Bước 2: Tạo Database Tables

Chạy migration hoặc init database:

**Option A: Dùng Alembic (Recommended)**
```bash
cd "Đồ án nhóm"
alembic upgrade head
```

**Option B: Tự động tạo tables**
```bash
cd "Đồ án nhóm/backend"
python -c "from backend.db import init_db; init_db()"
```

### Bước 3: Restart Backend Server

**Quan trọng**: Phải restart server sau khi thêm code mới!

```bash
# Dừng server hiện tại (Ctrl+C)
# Sau đó chạy lại:
python "Đồ án nhóm/backend/app_api.py"
```

### Bước 4: Kiểm Tra Logs

Khi server khởi động, tìm dòng:
```
INFO: Notifications endpoints registered
```

Nếu không thấy dòng này, có nghĩa là router không được đăng ký. Kiểm tra logs để xem lỗi gì.

### Bước 5: Kiểm Tra API

Sau khi restart, test endpoint:
```bash
curl http://localhost:8000/notifications/unread-count
```

Hoặc mở browser:
```
http://localhost:8000/docs
```

Tìm section "notifications" trong Swagger UI.

## Debug Steps

### 1. Kiểm tra Import
```python
python -c "from backend.notifications_endpoints import router; print('OK')"
```

### 2. Kiểm tra Models
```python
python -c "from backend.models import Notification; print('OK')"
```

### 3. Kiểm tra Database
```python
python -c "from backend.db import get_db; from backend.models import Notification; db = next(get_db()); print(db.query(Notification).count())"
```

## Common Issues

### Issue 1: ImportError
**Lỗi**: `ModuleNotFoundError: No module named 'backend'`

**Giải pháp**: Đảm bảo chạy từ đúng directory:
```bash
cd "Đồ án nhóm"
python -m backend.app_api
```

### Issue 2: Table không tồn tại
**Lỗi**: `Table 'notifications' doesn't exist`

**Giải pháp**: Chạy migration hoặc init_db()

### Issue 3: Router không được đăng ký
**Lỗi**: Không thấy log "Notifications endpoints registered"

**Giải pháp**: 
- Kiểm tra exception trong logs
- Đảm bảo file `notifications_endpoints.py` tồn tại
- Kiểm tra import path

## Verification

Sau khi fix, verify bằng cách:

1. **Check Swagger UI**: http://localhost:8000/docs
   - Tìm section "notifications"
   - Có 7 endpoints

2. **Test API**:
```bash
# Get notifications (cần auth)
curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:8000/notifications

# Get unread count (cần auth)
curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:8000/notifications/unread-count
```

3. **Check Logs**: Server logs không có exception khi khởi động

## Nếu Vẫn Không Hoạt Động

1. Kiểm tra file `backend/notifications_endpoints.py` có tồn tại không
2. Kiểm tra file `backend/models.py` có class `Notification` không
3. Kiểm tra `backend/app_api.py` có import và đăng ký router không
4. Xem full error logs khi server khởi động
5. Đảm bảo database connection hoạt động

## Contact

Nếu vẫn gặp vấn đề, kiểm tra:
- Full error logs
- Database connection
- Python version và dependencies

