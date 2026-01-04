# 🚀 Backend Run Setup - Hướng Dẫn Chạy Backend

## ✅ Đã Tích Hợp

### 1. File `__main__.py` đã được tạo
**Location:** `Đồ án nhóm/backend/__main__.py`

Cho phép chạy backend bằng cú pháp đơn giản:
```bash
python -m backend.app_api
```

Tương đương với:
```bash
python -m uvicorn app_api:app --reload --host 0.0.0.0 --port 8000
```

### 2. Shopping Support đã được tích hợp vào Web ✅

**Frontend:**
- ✅ Route `/shopping` đã có trong `App.jsx`
- ✅ Component `ShoppingSupport` đã import và sử dụng
- ✅ Menu item "Hỗ trợ mua sắm" đã có trong sidebar (đã bỏ `external: true`)

**Backend:**
- ✅ Router `shopping_tips_endpoints` đã được đăng ký trong `app_api.py`
- ✅ Endpoints `/shopping-support/*` hoạt động tốt

## 📋 Cách Chạy Backend

### Option 1: Sử dụng __main__.py (Khuyến nghị)
```bash
# Từ thư mục project root
python -m backend.app_api
```

### Option 2: Sử dụng uvicorn trực tiếp
```bash
cd "Đồ án nhóm/backend"
python -m uvicorn app_api:app --reload --host 0.0.0.0 --port 8000
```

### Option 3: Sử dụng script (nếu có)
```bash
cd "Đồ án nhóm/backend"
python app_api.py  # Nếu có __main__ block
```

## ⚙️ Cấu Hình Môi Trường

Có thể set các biến môi trường:

```bash
# Windows PowerShell
$env:HOST="0.0.0.0"
$env:PORT="8000"
$env:RELOAD="true"
python -m backend.app_api

# Linux/Mac
export HOST=0.0.0.0
export PORT=8000
export RELOAD=true
python -m backend.app_api
```

## 🔍 Kiểm Tra Shopping Support

### 1. Kiểm tra Backend Endpoints
Sau khi start backend, test các endpoints:

```bash
# Test shopping tips
curl http://localhost:8000/shopping-support/tips

# Test categories
curl http://localhost:8000/shopping-support/tips/categories

# Test knowledge articles
curl http://localhost:8000/shopping-support/knowledge
```

### 2. Kiểm tra Frontend
1. Start frontend server:
   ```bash
   cd "Đồ án nhóm/frontend"
   npm run dev
   ```

2. Mở browser: http://localhost:5173
3. Click vào menu "🛍️ Hỗ trợ mua sắm" trong sidebar
4. Kiểm tra các tabs:
   - Bài Viết (crawled articles)
   - Mẹo Vặt (shopping tips)
   - Kiến Thức & Review (knowledge articles)

## 📁 Files Đã Tạo/Modified

1. ✅ `backend/__main__.py` - Entry point mới
2. ✅ `frontend/src/components/LayoutShell.jsx` - Đã bỏ `external: true` từ shopping menu item
3. ✅ `frontend/src/App.jsx` - Route `/shopping` đã có
4. ✅ `frontend/src/pages/ShoppingSupport.jsx` - Component đã sẵn sàng
5. ✅ `backend/app_api.py` - Router đã được đăng ký

## ✅ Checklist Tích Hợp

- [x] Backend entry point (`__main__.py`) đã tạo
- [x] Shopping Support router đã đăng ký trong `app_api.py`
- [x] Frontend route `/shopping` đã có
- [x] Menu item trong sidebar đã được sửa (bỏ external)
- [x] Component ShoppingSupport đã import
- [x] API endpoints đã hoạt động

## 🚀 Quick Start

### Bước 1: Start Backend
```bash
# Từ thư mục project root
python -m backend.app_api
```

### Bước 2: Start Frontend (Terminal khác)
```bash
cd "Đồ án nhóm/frontend"
npm run dev
```

### Bước 3: Mở Browser
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Bước 4: Test Shopping Support
1. Đăng nhập (nếu cần)
2. Click "🛍️ Hỗ trợ mua sắm" trong sidebar
3. Test các tabs và tính năng

## 🔧 Troubleshooting

### Lỗi: Module not found 'backend.app_api'
**Giải pháp:** Đảm bảo đang chạy từ project root:
```bash
# Đúng:
python -m backend.app_api

# Sai:
cd backend
python -m backend.app_api  # Sẽ lỗi
```

### Lỗi: Shopping Support không hiển thị
**Giải pháp:**
1. Kiểm tra backend đã start chưa
2. Kiểm tra console browser có lỗi API không
3. Kiểm tra route `/shopping` trong App.jsx
4. Clear cache và reload

### Lỗi: Endpoints 404
**Giải pháp:**
1. Kiểm tra router đã được đăng ký trong `app_api.py`
2. Restart backend server
3. Kiểm tra logs backend

---

**Status:** ✅ Hoàn tất tích hợp

**Bây giờ bạn có thể:**
- Chạy backend bằng `python -m backend.app_api`
- Truy cập Shopping Support từ menu sidebar
- Sử dụng tất cả tính năng Shopping Support

