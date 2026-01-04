# Hướng Dẫn Nhanh: Fix Lỗi 403 Shopee

## Tình Trạng

Mobile API đã được bật và cải thiện nhưng vẫn có thể bị 403 do Shopee có bot detection mạnh.

## Giải Pháp Nhanh Nhất: Thêm Cookies Từ Browser

### Bước 1: Mở Browser và Đăng Nhập Shopee

1. Mở Chrome/Firefox
2. Vào https://shopee.vn
3. **Đăng nhập** vào tài khoản Shopee của bạn (nếu chưa)

### Bước 2: Lấy Cookies

**Cách 1: Dùng DevTools (Khuyến Nghị)**

1. Nhấn **F12** để mở DevTools
2. Vào tab **Application** (hoặc **Storage** trong Firefox)
3. Bên trái: **Cookies** → `https://shopee.vn`
4. Bạn sẽ thấy danh sách cookies như:
   - `csrftoken=abc123...`
   - `sessionid=xyz789...`
   - `_gid=GA1.2...`
   - ...

5. **Copy tất cả cookies** theo format:
   ```
   csrftoken=abc123; sessionid=xyz789; _gid=GA1.2.123456; ...
   ```

**Cách 2: Dùng Extension (Dễ Hơn)**

1. Cài extension **"Cookie Editor"** cho Chrome/Firefox
2. Mở extension
3. Chọn `https://shopee.vn`
4. Click "Export" hoặc "Copy as string"
5. Paste vào file text

### Bước 3: Set Cookies Vào Backend

**Option A: Environment Variable (Khuyến Nghị)**

Tạo file `.env` trong thư mục `Đồ án nhóm/backend/`:

```env
SHOPEE_COOKIES=csrftoken=abc123; sessionid=xyz789; _gid=GA1.2.123456; _ga=GA1.2.789012; ...
```

**Option B: Export Trong Terminal**

```bash
# Windows PowerShell
$env:SHOPEE_COOKIES="csrftoken=abc123; sessionid=xyz789; ..."

# Windows CMD
set SHOPEE_COOKIES=csrftoken=abc123; sessionid=xyz789; ...

# Linux/Mac
export SHOPEE_COOKIES="csrftoken=abc123; sessionid=xyz789; ..."
```

### Bước 4: Restart Backend

```bash
# Dừng backend (Ctrl+C)
# Rồi chạy lại
python "Đồ án nhóm/backend/app_api.py"
```

### Bước 5: Test Lại

Gửi request lại với URL sản phẩm. Bây giờ sẽ có cookies như user thật!

---

## Ví Dụ Cookie String Hoàn Chỉnh

```
csrftoken=8a7b6c5d4e3f2g1h0i9j8k7l6m5n4o3; sessionid=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6; _gid=GA1.2.1234567890.1234567890; _ga=GA1.2.9876543210.9876543210; SPC_ST=.; SPC_F=abc123def456; SPC_SI=xyz789; _fbp=fb.1.1234567890.1234567890; _hjid=abc123-def456-ghi789
```

**Lưu ý:** Cookie string của bạn sẽ khác, chỉ cần copy toàn bộ từ browser.

---

## Nếu Vẫn Không Được

1. **Kiểm tra cookies có đúng không:**
   - Đảm bảo đã copy đầy đủ
   - Không có dấu cách thừa ở đầu/cuối
   - Format: `key1=value1; key2=value2; ...`

2. **Refresh cookies:**
   - Cookies có thể hết hạn sau vài ngày
   - Lấy lại cookies từ browser và update

3. **Thử giải pháp khác:**
   - Dùng proxy (Giải pháp 3)
   - Hoặc Selenium/Playwright (Giải pháp 4)

---

## Tips

- ✅ Cookies từ browser đã đăng nhập thường rất hiệu quả
- ✅ Cookies có thể dùng nhiều lần (vài ngày đến vài tuần)
- ✅ Nếu bị block, chỉ cần refresh cookies từ browser
- ✅ Không cần đăng nhập lại Shopee mỗi lần crawl

