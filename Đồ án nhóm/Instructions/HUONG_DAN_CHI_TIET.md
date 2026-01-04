# 📖 Hướng Dẫn Chi Tiết - Sentiview AI

## 🎯 Mục Tiêu
Hướng dẫn từng bước để chạy sản phẩm Sentiview AI một cách hoàn chỉnh.

---

## BƯỚC 1: Kiểm Tra Môi Trường

### 1.1. Kiểm Tra Python
```powershell
python --version
```
**Kết quả mong đợi:** Python 3.9 hoặc cao hơn

**Nếu chưa có:**
- Download từ: https://www.python.org/downloads/
- ✅ Đánh dấu "Add Python to PATH" khi cài đặt

### 1.2. Kiểm Tra Node.js
```powershell
node --version
```
**Kết quả mong đợi:** Node.js 18 hoặc cao hơn

**Nếu chưa có:**
- Download từ: https://nodejs.org/
- Cài đặt phiên bản LTS (Long Term Support)

### 1.3. Kiểm Tra SQL Server
```powershell
# Kiểm tra SQL Server đang chạy
Get-Service -Name "MSSQL*" | Select-Object Name, Status
```
**Kết quả mong đợi:** Status = Running

**Nếu chưa chạy:**
- Mở SQL Server Configuration Manager
- Start SQL Server service

---

## BƯỚC 2: Setup Backend

### 2.1. Di Chuyển Đến Thư Mục Project
```powershell
cd "D:\Sentiment\Đồ án nhóm"
```

### 2.2. Activate Virtual Environment
```powershell
# Kiểm tra venv có tồn tại không
Test-Path .venv

# Nếu chưa có, tạo mới:
# python -m venv .venv

# Activate venv
.venv\Scripts\Activate.ps1
```

**Kết quả mong đợi:** Prompt hiển thị `(.venv)` ở đầu dòng

**Nếu lỗi "execution policy":**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 2.3. Install Dependencies
```powershell
# Đảm bảo đang trong venv (có (.venv) ở đầu prompt)
pip install --upgrade pip
pip install -r requirements.txt
```

**Thời gian:** 5-15 phút tùy tốc độ mạng

**Kiểm tra:**
```powershell
pip list | Select-String "fastapi"
pip list | Select-String "transformers"
```

### 2.4. Cấu Hình Environment Variables

Tạo file `.env` trong thư mục `backend/`:

```powershell
# Tạo file .env
New-Item -Path "backend\.env" -ItemType File -Force
```

Nội dung file `.env`:
```bash
# Database Configuration
USE_SQL_SERVER=true
SQL_SERVER_DRIVER=ODBC Driver 18 for SQL Server
SQL_SERVER_HOST=DESKTOP-9O80VBB\SQLEXPRESS
SQL_SERVER_DB=Sentiview
SQL_SERVER_USER=
SQL_SERVER_PASSWORD=

# API Key (optional - để trống nếu không cần)
API_KEY=

# Redis (optional - để trống nếu không có Redis)
REDIS_URL=

# Chatbot APIs (optional)
OPENAI_API_KEY=
GEMINI_API_KEY=

# Logging
LOG_LEVEL=INFO
```

**Lưu ý:** Điều chỉnh `SQL_SERVER_HOST` và `SQL_SERVER_DB` theo máy của bạn.

### 2.5. Test Database Connection
```powershell
python backend/test_db_connection.py
```

**Kết quả mong đợi:**
```
✅ Database connection successful!
✅ Database 'Sentiview' exists
✅ Can create tables
```

**Nếu lỗi:**
- Kiểm tra SQL Server đang chạy
- Kiểm tra connection string trong `.env`
- Có thể dùng SQLite: `USE_SQL_SERVER=false`

### 2.6. Test System Imports
```powershell
python backend/test_system.py
```

**Kết quả mong đợi:**
- ✅ Tất cả imports thành công
- ⚠️ Một số warnings có thể OK (Redis, optional modules)

**Nếu có lỗi import:**
- Chạy lại: `pip install -r requirements.txt`
- Kiểm tra venv đã activate chưa

---

## BƯỚC 3: Chạy Backend

### 3.1. Khởi Động Backend Server
```powershell
# Đảm bảo đang trong venv
python -m backend.app_api
```

**Kết quả mong đợi:**
```
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 3.2. Kiểm Tra Backend Hoạt Động

Mở browser và truy cập:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Status:** http://localhost:8000/status

**Kiểm tra:**
- ✅ Swagger UI hiển thị đầy đủ endpoints
- ✅ Endpoint `/status` trả về JSON với thông tin hệ thống
- ✅ Không có lỗi trong console

**Nếu có lỗi:**
- Xem logs trong console
- Kiểm tra database connection
- Kiểm tra model files trong `AI_models/outputs/`

---

## BƯỚC 4: Setup Frontend

### 4.1. Mở Terminal Mới
Mở PowerShell terminal mới (giữ backend đang chạy)

### 4.2. Di Chuyển Đến Thư Mục Frontend
```powershell
cd "D:\Sentiment\Đồ án nhóm\frontend"
```

### 4.3. Install Dependencies
```powershell
# Kiểm tra node_modules có tồn tại không
Test-Path node_modules

# Install dependencies
npm install
```

**Thời gian:** 2-5 phút

**Nếu lỗi:**
```powershell
# Xóa và cài lại
Remove-Item -Recurse -Force node_modules
Remove-Item package-lock.json
npm install
```

### 4.4. Cấu Hình Environment Variables

Tạo file `.env.local` trong thư mục `frontend/`:

```powershell
New-Item -Path ".env.local" -ItemType File -Force
```

Nội dung:
```bash
VITE_API_URL=http://localhost:8000
```

### 4.5. Chạy Frontend Development Server
```powershell
npm run dev
```

**Kết quả mong đợi:**
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3000/
  ➜  Network:  use --host to expose
```

---

## BƯỚC 5: Test Các Tính Năng

### 5.1. Test Homepage
1. Mở browser: http://localhost:3000
2. ✅ Homepage hiển thị đẹp
3. ✅ Sidebar menu hoạt động
4. ✅ Navigation giữa các pages OK

### 5.2. Test Phân Tích Shopee
1. Click "🛒 Phân Tích Shopee" trong sidebar
2. Nhập URL sản phẩm Shopee (ví dụ: `https://shopee.vn/product/...`)
3. Click "Phân tích"
4. ✅ Kết quả hiển thị với:
   - Recommendation: "Nên mua" / "Có thể mua" / etc.
   - Overall Score: 0-10
   - Charts và statistics
   - Comments và images

### 5.3. Test Phân Tích Đơn Lẻ
1. Click "Phân tích" trong sidebar
2. Nhập text: "Sản phẩm này rất tốt, tôi rất hài lòng"
3. Click "Phân tích"
4. ✅ Verdict hiển thị: "Đánh giá tốt" hoặc "Đánh giá chưa tốt"
5. ✅ Confidence score hiển thị
6. ✅ Keywords, summary, etc. hiển thị

### 5.4. Test Export
1. Sau khi phân tích sản phẩm
2. Click nút "Export"
3. Chọn format: JSON, CSV, Excel
4. ✅ File download thành công

### 5.5. Test Dashboard
1. Click "Dashboard" trong sidebar
2. ✅ Metrics hiển thị
3. ✅ Charts hiển thị (nếu có data)
4. ✅ Không có lỗi

### 5.6. Test Chatbot
1. Click "Chatbot" trong sidebar
2. Nhập câu hỏi: "Sản phẩm này có tốt không?"
3. ✅ Bot trả lời
4. ✅ Conversation history được lưu

---

## BƯỚC 6: Troubleshooting

### Lỗi 1: Backend không chạy
**Triệu chứng:** `ModuleNotFoundError` hoặc `ImportError`

**Giải pháp:**
```powershell
# 1. Kiểm tra venv đã activate chưa
# Prompt phải có (.venv) ở đầu

# 2. Install lại dependencies
pip install -r requirements.txt

# 3. Kiểm tra Python path
python -c "import sys; print(sys.path)"
```

### Lỗi 2: Database Connection Failed
**Triệu chứng:** `OperationalError: Could not connect`

**Giải pháp:**
```powershell
# 1. Kiểm tra SQL Server đang chạy
Get-Service -Name "MSSQL*"

# 2. Test connection
python backend/test_db_connection.py

# 3. Hoặc dùng SQLite (development)
# Trong .env: USE_SQL_SERVER=false
```

### Lỗi 3: Frontend Build Error
**Triệu chứng:** `Error: Cannot find module`

**Giải pháp:**
```powershell
cd frontend
Remove-Item -Recurse -Force node_modules
Remove-Item package-lock.json
npm install
npm run dev
```

### Lỗi 4: CORS Error
**Triệu chứng:** `CORS policy: No 'Access-Control-Allow-Origin'`

**Giải pháp:**
- Kiểm tra backend đang chạy ở port 8000
- Kiểm tra `VITE_API_URL` trong frontend `.env.local`
- Backend đã có CORS middleware, không cần config thêm

### Lỗi 5: Model Not Found
**Triệu chứng:** `FileNotFoundError: Model file not found`

**Giải pháp:**
- Model files là optional
- Hệ thống sẽ fallback nếu không có
- Kiểm tra `AI_models/outputs/` có model files không

---

## BƯỚC 7: Production Checklist

### Trước Khi Deploy:
- [ ] Tất cả tests pass
- [ ] Environment variables đã được config
- [ ] Database đã được setup
- [ ] API keys đã được config (nếu cần)
- [ ] Security settings đã được review
- [ ] Error handling đã được test
- [ ] Performance đã được optimize

### Production Environment:
- [ ] Use production database (không dùng SQLite)
- [ ] Setup Redis cho caching
- [ ] Configure proper CORS origins
- [ ] Setup monitoring (Sentry, etc.)
- [ ] Setup logging
- [ ] Setup backup strategy

---

## 📊 Tóm Tắt

### Đã Hoàn Thành:
1. ✅ Backend setup và chạy được
2. ✅ Frontend setup và chạy được
3. ✅ Database connection OK
4. ✅ Tất cả tính năng hoạt động

### Cần Làm:
1. ⚙️ Install dependencies (nếu chưa)
2. ⚙️ Config environment variables
3. ⚙️ Test các tính năng
4. ⚙️ Prepare demo data (nếu cần)

---

## 🎉 Kết Luận

Sau khi hoàn thành tất cả các bước trên, sản phẩm sẽ:
- ✅ Chạy trơn tru
- ✅ Tất cả tính năng hoạt động
- ✅ Sẵn sàng để demo
- ✅ Sẵn sàng để sử dụng thực tế

**Chúc bạn thành công!** 🚀

---

## 📞 Hỗ Trợ

Nếu gặp vấn đề:
1. Xem logs trong console
2. Kiểm tra `CHECKLIST.md`
3. Kiểm tra `QUICK_START.md`
4. Xem error messages cụ thể

**Good luck!** 🎊

