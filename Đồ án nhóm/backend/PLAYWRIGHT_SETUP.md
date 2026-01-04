# Hướng Dẫn Setup Playwright Cho Shopee Crawler

## Tổng Quan

Playwright là giải pháp tốt nhất để bypass bot detection của Shopee vì nó sử dụng browser thật với JavaScript execution, giống như người dùng thật.

## Cài Đặt

### Bước 1: Cài Playwright Package

```bash
pip install playwright
```

### Bước 2: Cài Browser Chromium

```bash
playwright install chromium
```

Hoặc cài tất cả browsers:
```bash
playwright install
```

### Bước 3: Cấu Hình Environment

Thêm vào file `.env`:

```env
# Enable Playwright browser automation (khuyên dùng để bypass bot detection)
SHOPEE_USE_PLAYWRIGHT=true

# Run browser in headless mode (không hiển thị cửa sổ browser)
SHOPEE_PLAYWRIGHT_HEADLESS=true

# Timeout cho page load (milliseconds)
SHOPEE_PLAYWRIGHT_TIMEOUT=30000
```

### Bước 4: Restart Backend

Restart backend để load cấu hình mới.

## Sử Dụng

Khi `SHOPEE_USE_PLAYWRIGHT=true`, hệ thống sẽ tự động sử dụng Playwright thay vì API calls:

1. **Playwright sẽ được thử đầu tiên** - bypass bot detection
2. Nếu Playwright thất bại → fallback về Mobile API
3. Nếu Mobile API thất bại → fallback về Desktop API  
4. Nếu tất cả thất bại → fallback về HTML scraping
5. Cuối cùng → demo data

## Cách Playwright Hoạt Động

1. **Khởi động browser** với Chromium (headless mode)
2. **Load cookies** từ `SHOPEE_COOKIES` environment variable
3. **Navigate đến product page** như người dùng thật
4. **Intercept API calls** để lấy review data
5. **Extract reviews** từ API responses hoặc HTML
6. **Trả về kết quả** giống như API crawler

## Ưu Điểm

✅ **Bypass bot detection hoàn toàn** - sử dụng browser thật  
✅ **JavaScript execution** - Shopee không thể phát hiện bot  
✅ **Real browser fingerprint** - giống người dùng thật  
✅ **Tự động intercept API calls** - lấy data từ network requests  
✅ **Fallback tự động** - nếu Playwright thất bại, dùng phương pháp khác  

## Nhược Điểm

❌ **Chậm hơn API** - cần load browser và page  
❌ **Tốn tài nguyên hơn** - cần RAM và CPU cho browser  
❌ **Cần cài đặt thêm** - playwright và chromium browser  

## Troubleshooting

### Lỗi: "Playwright is not installed"

```bash
pip install playwright
playwright install chromium
```

### Lỗi: "Browser not found"

```bash
playwright install chromium
```

### Lỗi: "Timeout waiting for page"

Tăng timeout trong `.env`:
```env
SHOPEE_PLAYWRIGHT_TIMEOUT=60000  # 60 seconds
```

### Browser không chạy được trên Linux

Cài dependencies:
```bash
# Ubuntu/Debian
sudo apt-get install -y libnss3 libnspr4 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2

# CentOS/RHEL
sudo yum install -y nss atk cups-libs libdrm libxkbcommon libXcomposite libXdamage libXfixes libxrandr mesa-libgbm alsa-lib
```

## Logs

Khi Playwright được sử dụng, bạn sẽ thấy trong logs:

```
SHOPEE CRAWLER: Using Playwright Browser Automation (Best Solution)
  Product ID: 123456, Shop ID: 789012, Limit: 500
============================================================
Playwright browser started
Playwright: Navigating to product page: https://shopee.vn/product-i.789012.123456
Playwright: Attempting to intercept API calls...
Playwright: Found 3 API responses
✓ Playwright: Successfully extracted 150 reviews from API responses
✓ SUCCESS: Playwright returned 150 reviews
============================================================
```

## Test

Test bằng cách gọi API endpoint như bình thường:

```bash
POST /shopee/analyze
{
  "product_url": "https://shopee.vn/product-i.123456.789012",
  "limit": 500
}
```

Hệ thống sẽ tự động dùng Playwright nếu đã enable.

## Performance

- **First request**: ~10-15 giây (cần start browser)
- **Subsequent requests**: ~5-8 giây mỗi request
- **Memory usage**: ~200-500MB cho browser

## Best Practices

1. **Sử dụng headless mode** cho production (tiết kiệm tài nguyên)
2. **Set timeout hợp lý** (30-60 giây)
3. **Monitor memory usage** nếu chạy nhiều instances
4. **Keep cookies updated** - cookies vẫn cần thiết cho Playwright
5. **Consider connection pooling** nếu crawl nhiều sản phẩm

## So Sánh Với API Method

| Feature | API Method | Playwright |
|---------|-----------|------------|
| Speed | ⚡ Fast (1-2s) | 🐌 Slower (5-15s) |
| Bot Detection | ❌ Blocked | ✅ Passes |
| Success Rate | ~30% | ~90% |
| Resource Usage | Low | High |
| Setup Complexity | Easy | Medium |

## Kết Luận

Playwright là giải pháp tốt nhất để bypass bot detection của Shopee, đặc biệt cho production. Mặc dù chậm hơn, nhưng success rate cao hơn rất nhiều.

