# 🗄️ Hướng Dẫn Kết Nối SQL Server

Hệ thống đã được cấu hình để kết nối với SQL Server. Hướng dẫn này sẽ giúp bạn thiết lập kết nối.

## 📋 Yêu Cầu

1. **SQL Server đã cài đặt và chạy**
   - Server: `DESKTOP-9O80VBB\SQLEXPRESS`
   - Database: `Sentiview`

2. **ODBC Driver 18 for SQL Server** đã được cài đặt
   - Kiểm tra: Control Panel > Administrative Tools > ODBC Data Sources (64-bit)

3. **Python packages**:
   ```bash
   pip install pyodbc sqlalchemy
   ```

## 🔧 Cấu Hình

### Option 1: Sử dụng Windows Authentication (Khuyến nghị)

Không cần cấu hình gì thêm, hệ thống sẽ tự động sử dụng Windows Authentication.

### Option 2: Sử dụng SQL Authentication

Nếu bạn muốn dùng SQL Authentication, set environment variables:

```bash
export SQL_SERVER_USER="your_username"
export SQL_SERVER_PASSWORD="your_password"
export USE_SQL_SERVER="true"
```

Hoặc tạo file `.env` trong thư mục backend:

```env
SQL_SERVER_USER=sa
SQL_SERVER_PASSWORD=your_password
USE_SQL_SERVER=true
```

### Option 3: Tùy chỉnh Connection String

Bạn có thể override toàn bộ bằng cách set `DATABASE_URL`:

```bash
export DATABASE_URL="mssql+pyodbc://username:password@DESKTOP-9O80VBB\\SQLEXPRESS/Sentiview?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=Yes&Encrypt=No"
```

## 🚀 Khởi Tạo Database

### Bước 1: Tạo Database (nếu chưa có)

Mở SQL Server Management Studio (SSMS) và chạy:

```sql
CREATE DATABASE Sentiview;
GO
```

### Bước 2: Khởi tạo Tables

Chạy script Python để tạo tables:

```bash
cd "Đồ án nhóm"
python -m backend.init_db
```

Hoặc chạy server, tables sẽ tự động được tạo:

```bash
python -m backend.app_api
```

## ✅ Kiểm Tra Kết Nối

### Test Connection

Tạo file test:

```python
# test_db.py
from backend.db import engine
from sqlalchemy import text

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT @@VERSION"))
        version = result.fetchone()[0]
        print(f"✅ Kết nối thành công!")
        print(f"SQL Server Version: {version}")
except Exception as e:
    print(f"❌ Lỗi kết nối: {e}")
```

Chạy:
```bash
python test_db.py
```

## 🔍 Troubleshooting

### Lỗi: "ODBC Driver 18 for SQL Server" not found

**Giải pháp:**
1. Tải và cài đặt ODBC Driver 18 từ Microsoft
2. Hoặc thay đổi driver trong config:
   ```python
   SQL_SERVER_DRIVER = "ODBC Driver 17 for SQL Server"  # hoặc version khác
   ```

### Lỗi: "Login failed for user"

**Giải pháp:**
1. Kiểm tra SQL Server đang chạy
2. Kiểm tra Windows Authentication được bật
3. Hoặc sử dụng SQL Authentication với user/password đúng

### Lỗi: "Cannot open database"

**Giải pháp:**
1. Đảm bảo database `Sentiview` đã được tạo
2. Kiểm tra quyền truy cập của user

### Lỗi: "TrustServerCertificate"

Nếu gặp lỗi về certificate, đảm bảo connection string có:
- `TrustServerCertificate=Yes`
- `Encrypt=No` (cho local development)

## 📝 Lưu Ý

1. **Connection Pooling**: Hệ thống sử dụng connection pooling để tối ưu hiệu suất
2. **Migrations**: Sử dụng Alembic cho migrations trong production
3. **Backup**: Nhớ backup database thường xuyên
4. **Security**: Trong production, sử dụng encrypted connections và strong passwords

## 🔄 Chuyển Đổi Từ SQLite

Nếu bạn đang dùng SQLite và muốn chuyển sang SQL Server:

1. Export data từ SQLite
2. Import vào SQL Server
3. Cập nhật `USE_SQL_SERVER=true`
4. Restart server

## 📊 Kiểm Tra Tables

Sau khi khởi tạo, bạn sẽ có các tables:
- `users` - Người dùng
- `complaints` - Khiếu nại
- `analysis_results` - Kết quả phân tích

Kiểm tra trong SSMS:
```sql
USE Sentiview;
SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES;
```

