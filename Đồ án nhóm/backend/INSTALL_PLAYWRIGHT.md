# Hướng Dẫn Cài Đặt Playwright

## Vấn Đề Hiện Tại

Từ log, bạn gặp lỗi:
```
Playwright crawler error: It looks like you are using Playwright Sync API inside the asyncio loop.
Please use the Async API instead.
```

Code đã được fix để chạy Playwright trong thread pool, nhưng bạn cần cài đặt Playwright trước.

## Bước 1: Cài Đặt Playwright

```bash
# Activate virtual environment (nếu đang dùng)
.venv\Scripts\activate  # Windows
# hoặc
source .venv/bin/activate  # Linux/Mac

# Cài Playwright package
pip install playwright

# Cài Chromium browser
playwright install chromium
```

## Bước 2: Enable Playwright trong .env

Thêm vào file `Đồ án nhóm/backend/.env`:

```env
# Enable Playwright browser automation
SHOPEE_USE_PLAYWRIGHT=true
SHOPEE_PLAYWRIGHT_HEADLESS=true
SHOPEE_PLAYWRIGHT_TIMEOUT=60000
```

## Bước 3: Kiểm Tra Cookies

Đảm bảo cookies vẫn có trong `.env`:

```env
SHOPEE_COOKIES=SPC_CDS_CHAT=...; SPC_CLIENTID=...; ...
```

## Bước 4: Restart Backend

Restart backend để load cấu hình mới.

## Test

Sau khi restart, test lại và bạn sẽ thấy trong log:
- `SHOPEE CRAWLER: Using Playwright Browser Automation (Best Solution)`
- `Playwright browser started`
- `✓ SUCCESS: Playwright returned X reviews`

## Troubleshooting

### Lỗi: "Playwright is not installed"

Chạy lại:
```bash
pip install playwright
playwright install chromium
```

### Lỗi: "Browser not found"

```bash
playwright install chromium
```

### Cookies vẫn không được load

Kiểm tra file `.env` có cookies không, và restart backend.

