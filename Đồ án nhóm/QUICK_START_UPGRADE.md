# 🚀 Quick Start - Local Development Setup

Hướng dẫn nhanh để chạy Sentiview AI trên local cho demo sản phẩm.

---

## 📋 Prerequisites

Đảm bảo bạn đã cài đặt:
- ✅ Python 3.9+
- ✅ Node.js 18+
- ✅ PostgreSQL (hoặc SQLite)
- ✅ Redis (optional, nhưng recommended)

---

## 🔧 Bước 1: Setup Backend (5 phút)

### 1.1. Cài đặt Dependencies

```bash
# Di chuyển vào thư mục backend
cd "Đồ án nhóm"

# Tạo virtual environment (nếu chưa có)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Cài đặt dependencies
pip install -r requirements.txt

# Cài thêm httpx cho OAuth2 (nếu chưa có)
pip install httpx
```

### 1.2. Cấu hình Environment Variables

Tạo hoặc cập nhật file `.env` trong thư mục `backend/`:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/sentiview
# hoặc SQLite (đơn giản hơn cho demo):
# DATABASE_URL=sqlite:///./sentiview.db

# JWT Secret
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production

# Redis (optional - nếu không có Redis, bỏ qua)
REDIS_URL=redis://localhost:6379/0

# Frontend URL (cho OAuth2 redirect)
FRONTEND_URL=http://localhost:5173

# OAuth2 Providers (optional - có thể bỏ qua nếu chưa setup)
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_secret
GITHUB_CLIENT_ID=your_github_client_id
GITHUB_CLIENT_SECRET=your_github_secret
FACEBOOK_CLIENT_ID=your_facebook_app_id
FACEBOOK_CLIENT_SECRET=your_facebook_secret

# Other settings
INIT_DB=1
PRELOAD_MODELS=false
```

### 1.3. Chạy Database Migration (nếu cần)

```bash
# Nếu dùng PostgreSQL, đảm bảo database đã được tạo
# Nếu dùng SQLite, file sẽ tự động tạo

# Chạy migration để thêm OAuth2 fields (nếu chưa có)
python backend/migrations/add_oauth_fields.py
```

### 1.4. Khởi động Backend

```bash
# Từ thư mục "Đồ án nhóm"
python -m backend.app_api
```

Backend sẽ chạy tại: **http://localhost:8000**

Kiểm tra: Mở browser và truy cập http://localhost:8000/docs để xem Swagger UI

---

## 🎨 Bước 2: Setup Frontend (3 phút)

### 2.1. Cài đặt Dependencies

```bash
# Di chuyển vào thư mục frontend
cd "Đồ án nhóm/frontend"

# Cài đặt dependencies
npm install

# Cài thêm React Query (nếu chưa có)
npm install @tanstack/react-query
```

### 2.2. Cấu hình Environment Variables

Tạo file `.env` trong thư mục `frontend/` (nếu chưa có):

```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

### 2.3. Khởi động Frontend

```bash
# Từ thư mục frontend
npm run dev
```

Frontend sẽ chạy tại: **http://localhost:5173**

---

## ✅ Bước 3: Kiểm Tra (2 phút)

### 3.1. Kiểm tra Backend

1. Mở browser: http://localhost:8000/docs
2. Kiểm tra các endpoints:
   - `/health` - Health check
   - `/auth/oauth2/providers` - OAuth2 providers
   - `/analytics/dashboard` - Dashboard stats

### 3.2. Kiểm tra Frontend

1. Mở browser: http://localhost:5173
2. Kiểm tra:
   - ✅ Trang chủ load được
   - ✅ Login page có OAuth2 buttons (nếu đã setup)
   - ✅ Dashboard hiển thị (nếu đã login)

### 3.3. Test OAuth2 (Optional - nếu đã setup)

1. Click vào button "Google" hoặc "GitHub" trên Login page
2. Nếu chưa setup OAuth2, buttons sẽ không hoạt động (không sao, vẫn có thể login bằng email/password)

---

## 🔐 Bước 4: Setup OAuth2 (Optional - 10 phút)

**Lưu ý:** OAuth2 là optional. Bạn vẫn có thể demo sản phẩm mà không cần OAuth2.

### 4.1. Google OAuth2

1. Truy cập: https://console.cloud.google.com/
2. Tạo project mới (hoặc chọn project có sẵn)
3. Enable **Google+ API**
4. Vào **Credentials** → **Create Credentials** → **OAuth 2.0 Client ID**
5. Application type: **Web application**
6. Authorized redirect URIs: `http://localhost:5173/auth/callback/google`
7. Copy **Client ID** và **Client Secret** vào `.env`:
   ```env
   GOOGLE_CLIENT_ID=paste_client_id_here
   GOOGLE_CLIENT_SECRET=paste_client_secret_here
   ```

### 4.2. GitHub OAuth2

1. Truy cập: https://github.com/settings/developers
2. Click **New OAuth App**
3. Application name: `Sentiview AI Local`
4. Homepage URL: `http://localhost:5173`
5. Authorization callback URL: `http://localhost:5173/auth/callback/github`
6. Copy **Client ID** và **Client Secret** vào `.env`:
   ```env
   GITHUB_CLIENT_ID=paste_client_id_here
   GITHUB_CLIENT_SECRET=paste_client_secret_here
   ```

### 4.3. Restart Backend

Sau khi thêm OAuth2 credentials, restart backend:

```bash
# Dừng backend (Ctrl+C)
# Chạy lại
python -m backend.app_api
```

---

## 🔔 Bước 5: Test WebSocket (Optional - 2 phút)

### 5.1. Kiểm tra WebSocket Connection

1. Login vào ứng dụng
2. Mở browser Console (F12)
3. Kiểm tra log: `WebSocket connected`
4. Nếu thấy `Connected: true` → WebSocket hoạt động ✅

### 5.2. Test Notifications

WebSocket sẽ tự động kết nối khi user đã login. Không cần setup thêm.

---

## 📊 Bước 6: Test Dashboard (2 phút)

### 6.1. Tạo Dữ Liệu Mẫu (nếu chưa có)

1. Login vào ứng dụng
2. Vào trang **Phân Tích** (`/analysis`)
3. Phân tích một vài văn bản để tạo dữ liệu
4. Hoặc vào **Shopee Analysis** để crawl reviews

### 6.2. Xem Dashboard

1. Vào trang **Dashboard** (`/dashboard`)
2. Nếu có dữ liệu, bạn sẽ thấy:
   - ✅ Summary statistics
   - ✅ Charts (trends, platform distribution)
   - ✅ Insights

### 6.3. Test Enhanced Dashboard (nếu đã tích hợp)

1. Vào `/dashboard-enhanced` (nếu route đã được thêm)
2. Hoặc thay thế route `/dashboard` bằng `DashboardEnhanced` component

---

## 🐛 Troubleshooting

### Backend không start

**Lỗi:** `ModuleNotFoundError: No module named 'backend'`
- **Giải pháp:** Chạy từ thư mục `Đồ án nhóm`: `python -m backend.app_api`

**Lỗi:** `Connection refused` (database)
- **Giải pháp:** 
  - Kiểm tra PostgreSQL đang chạy
  - Hoặc đổi sang SQLite: `DATABASE_URL=sqlite:///./sentiview.db`

**Lỗi:** `Redis connection failed`
- **Giải pháp:** 
  - Cài Redis: `docker run -d -p 6379:6379 redis:7-alpine`
  - Hoặc bỏ qua Redis (một số tính năng sẽ không hoạt động)

### Frontend không start

**Lỗi:** `Cannot find module '@tanstack/react-query'`
- **Giải pháp:** `npm install @tanstack/react-query`

**Lỗi:** `Network Error` khi gọi API
- **Giải pháp:** 
  - Kiểm tra backend đang chạy tại `http://localhost:8000`
  - Kiểm tra `VITE_API_URL` trong `.env`

### OAuth2 không hoạt động

**Lỗi:** `redirect_uri_mismatch`
- **Giải pháp:** Đảm bảo redirect URI trong OAuth2 provider khớp chính xác với `FRONTEND_URL/auth/callback/{provider}`

**Lỗi:** Buttons không hiển thị
- **Giải pháp:** 
  - Kiểm tra file `Login.jsx` đã được cập nhật
  - Kiểm tra console có lỗi JavaScript không

### WebSocket không kết nối

**Lỗi:** `WebSocket connection failed`
- **Giải pháp:** 
  - Kiểm tra backend đang chạy
  - Kiểm tra user đã login (cần JWT token)
  - Kiểm tra `VITE_WS_URL` trong `.env`

---

## 📝 Quick Commands Reference

```bash
# Backend
cd "Đồ án nhóm"
python -m backend.app_api

# Frontend
cd "Đồ án nhóm/frontend"
npm run dev

# Install dependencies
pip install -r requirements.txt  # Backend
npm install  # Frontend

# Check ports
# Backend: http://localhost:8000
# Frontend: http://localhost:5173
```

---

## ✅ Checklist Demo

Trước khi demo, đảm bảo:

- [ ] Backend chạy tại http://localhost:8000
- [ ] Frontend chạy tại http://localhost:5173
- [ ] Database connected (PostgreSQL hoặc SQLite)
- [ ] Redis running (optional)
- [ ] Có thể login bằng email/password
- [ ] OAuth2 buttons hiển thị (nếu đã setup)
- [ ] Dashboard hiển thị data (nếu có)
- [ ] WebSocket connected (check console)

---

## 🎯 Demo Flow

1. **Mở trang chủ**: http://localhost:5173
2. **Login**: Click "Đăng nhập" → Nhập email/password hoặc dùng OAuth2
3. **Phân tích văn bản**: Vào `/analysis` → Nhập text → Phân tích
4. **Xem Dashboard**: Vào `/dashboard` → Xem statistics và charts
5. **Test Chatbot**: Vào `/chatbot` → Chat với AI
6. **Shopee Analysis**: Vào `/shopee` → Phân tích sản phẩm Shopee

---

## 💡 Tips

- **Không có Redis?** Một số tính năng caching và background jobs sẽ không hoạt động, nhưng core features vẫn OK
- **Không có OAuth2?** Vẫn có thể demo với email/password login
- **SQLite cho demo?** Hoàn toàn OK, dễ setup hơn PostgreSQL
- **Cần dữ liệu mẫu?** Phân tích vài văn bản hoặc crawl Shopee products để tạo data

---

## 🆘 Cần Giúp?

1. Check logs:
   - Backend: Terminal nơi chạy `python -m backend.app_api`
   - Frontend: Browser Console (F12)
2. Check documentation:
   - `ARCHITECTURE_IMPROVEMENT_PLAN.md` - Chi tiết kỹ thuật
   - `IMPLEMENTATION_CHECKLIST.md` - Step-by-step guide
3. Common issues:
   - Port đã được sử dụng? Đổi port trong config
   - Module not found? Cài lại dependencies
   - Database error? Check connection string

---

**Chúc bạn demo thành công! 🚀**

*Last Updated: 2024*
