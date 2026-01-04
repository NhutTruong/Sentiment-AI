# Giải Pháp Cho Lỗi 403 Khi Crawl Shopee

## Vấn Đề

Shopee có hệ thống bot detection mạnh, thường trả về **403 Forbidden** khi phát hiện automated requests.

## Các Giải Pháp (Từ Dễ Đến Khó)

### ✅ Giải Pháp 1: Bật Mobile API (ĐÃ BẬT MẶC ĐỊNH - Hoàn Thiện)

Mobile API thường ít bị chặn hơn desktop API.

**Trạng thái:**
- ✅ **ĐÃ BẬT MẶC ĐỊNH** - Không cần cấu hình gì
- ✅ **Đã hoàn thiện** với pagination, error handling, logging
- ✅ **Tự động được sử dụng** khi crawl

**Nếu vẫn bị 403:**
- Mobile API đã được optimize nhưng Shopee vẫn có thể block
- **Khuyến nghị:** Kết hợp với Giải pháp 2 (Cookies từ browser) để tăng tỷ lệ thành công

**Ưu điểm:**
- Đã bật mặc định, không cần cấu hình
- Thường hiệu quả hơn desktop API
- Có pagination đầy đủ, error handling tốt

---

### ✅ Giải Pháp 2: Sử Dụng Proxy (Khuyến Nghị Cho Production)

Rotating proxies giúp tránh bị block IP.

**Cách làm:**
1. Lấy danh sách proxy (free hoặc paid):
   - Free: https://www.proxy-list.download/
   - Paid: Bright Data, Smartproxy, Oxylabs

2. Set biến môi trường:
   ```bash
   export PROXY_LIST="http://user:pass@proxy1:port,http://user:pass@proxy2:port,http://proxy3:port"
   ```
   
   Hoặc trong `.env`:
   ```
   PROXY_LIST=http://proxy1:port,http://proxy2:port,http://proxy3:port
   ```

3. Restart backend

**Ưu điểm:**
- Tránh block IP
- Có thể crawl nhiều requests
- Phù hợp production

---

### ✅ Giải Pháp 3: Sử Dụng Cookies Từ Browser (Hiệu Quả)

Copy cookies từ browser khi đã đăng nhập Shopee.

**Cách làm:**

1. **Mở browser và đăng nhập Shopee:**
   - Vào https://shopee.vn
   - Đăng nhập (nếu chưa)
   - Mở DevTools (F12)
   - Vào tab **Network**
   - Reload trang
   - Tìm request đến `shopee.vn`
   - Copy giá trị của header `Cookie`

2. **Hoặc export cookies bằng extension:**
   - Cài extension "Cookie Editor" hoặc "Get cookies.txt"
   - Export cookies cho shopee.vn
   - Copy toàn bộ cookie string

3. **Set biến môi trường:**
   ```bash
   export SHOPEE_COOKIES="your_cookie_string_here"
   ```
   
   Ví dụ:
   ```
   SHOPEE_COOKIES="csrftoken=abc123; sessionid=xyz789; _gid=GA1.2..."
   ```

4. **Backend sẽ tự động sử dụng cookies này**

**Ưu điểm:**
- Rất hiệu quả (như user thật)
- Cookies có thể dùng nhiều lần
- Không cần proxy

**Lưu ý:**
- Cookies có thể hết hạn sau vài ngày/tuần
- Cần refresh cookies định kỳ

---

### ⚙️ Giải Pháp 4: Selenium/Playwright (Phức Tạp Nhưng Hiệu Quả)

Sử dụng browser automation để crawl như người dùng thật.

**Cần cài đặt:**
```bash
pip install selenium undetected-chromedriver
# hoặc
pip install playwright
```

**Ưu điểm:**
- Hoạt động như browser thật
- Rất khó bị phát hiện
- Có thể handle JavaScript

**Nhược điểm:**
- Cần cài browser driver
- Chậm hơn requests trực tiếp
- Tốn tài nguyên hơn

---

### 🔧 Giải Pháp 5: Cải Thiện Headers & User-Agent

Cập nhật headers để giống browser thật hơn.

**Code đã tự động làm điều này, nhưng bạn có thể:**
1. Tự update User-Agent mới nhất
2. Thêm các headers bổ sung từ browser thật

---

## Hướng Dẫn Nhanh

### Test Nhanh (Không Cần Cấu Hình)

1. **Bật Mobile API:**
   ```bash
   export SHOPEE_USE_MOBILE_API=true
   python "Đồ án nhóm/backend/app_api.py"
   ```

2. **Test lại URL:**
   ```
   POST /shopee/analyze
   {
     "product_url": "https://shopee.vn/product-name-i.123456.7890123"
   }
   ```

### Production Setup (Khuyến Nghị)

1. **Tạo file `.env` trong thư mục backend:**
   ```env
   # Bật Mobile API
   SHOPEE_USE_MOBILE_API=true
   
   # Thêm cookies từ browser (nếu có)
   SHOPEE_COOKIES=csrftoken=abc; sessionid=xyz; ...
   
   # Thêm proxy (nếu có)
   PROXY_LIST=http://proxy1:port,http://proxy2:port
   ```

2. **Hoặc set environment variables trước khi chạy:**
   ```bash
   export SHOPEE_USE_MOBILE_API=true
   export SHOPEE_COOKIES="your_cookies_here"
   export PROXY_LIST="http://proxy1:port,http://proxy2:port"
   python "Đồ án nhóm/backend/app_api.py"
   ```

---

## Cách Lấy Cookies Từ Browser

### Chrome/Edge:
1. Mở https://shopee.vn và đăng nhập
2. Nhấn F12 (DevTools)
3. Vào tab **Application** (hoặc **Storage**)
4. Bên trái: **Cookies** > `https://shopee.vn`
5. Copy tất cả cookies dạng:
   ```
   csrftoken=abc123; sessionid=xyz789; _gid=GA1.2.123; ...
   ```

### Firefox:
1. Mở https://shopee.vn và đăng nhập
2. Nhấn F12 (DevTools)
3. Vào tab **Storage**
4. Bên trái: **Cookies** > `https://shopee.vn`
5. Copy cookies

### Hoặc Dùng Extension:
- **Cookie Editor** (Chrome/Firefox)
- **EditThisCookie** (Chrome)
- **Get cookies.txt LOCALLY** (Firefox)

---

## Debug

Nếu vẫn bị 403, kiểm tra logs:

```bash
# Xem logs chi tiết
tail -f logs/app.log

# Hoặc trong console Python
```

**Các dấu hiệu:**
- `403 error at offset 0` → Bị block ngay lập tức
- `Mobile API returned status 403` → Mobile API cũng bị block
- `No review elements found in HTML` → HTML scraping cũng fail

**Giải pháp tiếp theo:**
1. Thử lại sau vài phút (có thể bị rate limit tạm thời)
2. Thêm cookies từ browser
3. Sử dụng proxy
4. Thử Selenium/Playwright

---

## Thứ Tự Ưu Tiên Giải Pháp

1. ✅ **Bật Mobile API** (`SHOPEE_USE_MOBILE_API=true`) - Thử trước
2. ✅ **Thêm Cookies** (`SHOPEE_COOKIES`) - Nếu vẫn fail
3. ✅ **Sử dụng Proxy** (`PROXY_LIST`) - Cho production
4. ⚙️ **Selenium/Playwright** - Nếu vẫn không được

---

## Test

Sau khi cấu hình, test lại:

```bash
curl -X POST http://localhost:8000/shopee/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "product_url": "https://shopee.vn/Khăn-Tắm-Gội-Lau-Mặt-Châu-Âu-LOTUS-100-Cotton-Mềm-Mịn-Thấm-Hút-Dùng-Cho-Gia-Đình-Spa-Khách-Sạn-i.233958535.7167929427",
    "limit": 100
  }'
```

Nếu thành công, bạn sẽ thấy:
- `Mobile API returned X reviews` (nếu dùng mobile API)
- Hoặc `Total reviews: X` trong response

