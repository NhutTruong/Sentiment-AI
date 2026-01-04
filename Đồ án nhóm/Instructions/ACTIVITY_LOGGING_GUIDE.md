# 📝 Hướng Dẫn Activity Logging

## Tổng Quan

Hệ thống Activity Logging tự động lưu lại mọi hoạt động của người dùng khi họ đã đăng nhập. Nếu người dùng không đăng nhập, các hoạt động sẽ không được lưu lại.

## ✅ Tính Năng

### 1. Tự Động Log Activities
- ✅ Tự động log mọi API request khi user đã đăng nhập
- ✅ Không log khi user chưa đăng nhập
- ✅ Log cả login và register activities
- ✅ Track IP address, user agent, request duration

### 2. Activity Types
Hệ thống tự động phân loại activities:
- `sentiment_analysis` - Phân tích sentiment
- `product_analysis` - Phân tích sản phẩm
- `shopee_analysis` - Phân tích Shopee
- `batch_analysis` - Phân tích hàng loạt
- `product_comparison` - So sánh sản phẩm
- `export` - Export dữ liệu
- `chatbot_query` - Chatbot queries
- `crawl` - Crawler activities
- `login` - Đăng nhập
- `register` - Đăng ký
- `view_dashboard` - Xem dashboard
- `view_report` - Xem báo cáo
- `other` - Các hoạt động khác

### 3. Security
- ✅ Tự động loại bỏ thông tin nhạy cảm (password, token, api_key)
- ✅ Giới hạn kích thước request data
- ✅ Chỉ lưu metadata, không lưu toàn bộ response

## 🚀 Sử Dụng

### 1. Đăng Ký và Đăng Nhập

Khi user đăng ký hoặc đăng nhập, activity sẽ tự động được log:

```bash
# Đăng ký
POST /auth/register
{
  "email": "user@example.com",
  "password": "password123"
}

# Đăng nhập
POST /auth/token
{
  "username": "user@example.com",
  "password": "password123"
}
```

### 2. Xem Activity Logs của Mình

```bash
# Lấy danh sách activities
GET /activities/me?limit=100&offset=0

# Lọc theo activity type
GET /activities/me?activity_type=sentiment_analysis

# Lọc theo thời gian
GET /activities/me?start_date=2024-01-01T00:00:00Z&end_date=2024-01-31T23:59:59Z
```

**Response:**
```json
[
  {
    "id": 1,
    "user_id": 1,
    "activity_type": "sentiment_analysis",
    "endpoint": "/sentiment",
    "method": "POST",
    "request_data": "{\"text\": \"Sản phẩm tốt\"}",
    "response_status": 200,
    "ip_address": "192.168.1.1",
    "user_agent": "Mozilla/5.0...",
    "duration_ms": 150.5,
    "created_at": "2024-01-15T10:30:00Z"
  }
]
```

### 3. Xem Activity Statistics

```bash
# Thống kê activities trong 30 ngày
GET /activities/me/stats?days=30
```

**Response:**
```json
{
  "total_activities": 150,
  "period_days": 30,
  "activities_by_type": {
    "sentiment_analysis": 50,
    "product_analysis": 30,
    "export": 20,
    "chatbot_query": 50
  },
  "activities_by_day": [
    {"date": "2024-01-15", "count": 10},
    {"date": "2024-01-16", "count": 15}
  ]
}
```

### 4. Admin - Xem Activities của User Khác

Chỉ admin mới có thể xem activities của user khác:

```bash
# Xem activities của user ID 2
GET /activities/user/2?limit=100

# Thống kê activities của user ID 2
GET /activities/user/2/stats?days=30
```

## 🗄️ Database Schema

### ActivityLog Table

```sql
CREATE TABLE activity_logs (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    activity_type VARCHAR(100) NOT NULL,
    endpoint VARCHAR(255) NOT NULL,
    method VARCHAR(10) NOT NULL,
    request_data TEXT,
    response_status INTEGER,
    ip_address VARCHAR(45),
    user_agent VARCHAR(500),
    duration_ms FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Indexes

- `idx_activity_user_id` - User ID
- `idx_activity_type` - Activity type
- `idx_activity_created_at` - Created date
- `idx_activity_user_created` - Composite (user_id, created_at)
- `idx_activity_user_type` - Composite (user_id, activity_type)

## 🔧 Cấu Hình

### Excluded Endpoints

Các endpoints sau sẽ KHÔNG được log:
- `/health/*` - Health checks
- `/metrics` - Prometheus metrics
- `/docs`, `/redoc`, `/openapi.json` - API documentation
- `/auth/token` - Login (log riêng)
- `/auth/register` - Register (log riêng)
- `/auth/me` - Check login status

### Tùy Chỉnh Activity Type

Bạn có thể tùy chỉnh cách xác định activity type trong `activity_middleware.py`:

```python
def get_activity_type_from_path(path: str, method: str) -> str:
    # Customize logic here
    ...
```

## 📊 Monitoring

### Xem Logs trong Database

```sql
-- Tất cả activities của user
SELECT * FROM activity_logs WHERE user_id = 1 ORDER BY created_at DESC;

-- Activities theo type
SELECT activity_type, COUNT(*) 
FROM activity_logs 
WHERE user_id = 1 
GROUP BY activity_type;

-- Activities trong ngày
SELECT DATE(created_at) as date, COUNT(*) as count
FROM activity_logs
WHERE user_id = 1
GROUP BY DATE(created_at)
ORDER BY date DESC;
```

## 🔒 Privacy & Security

### Data Sanitization

Hệ thống tự động loại bỏ:
- Passwords
- Tokens
- API keys
- Secrets
- Authorization headers

### Request Data Limiting

- Maximum length: 1000 characters
- Truncated nếu quá dài
- Chỉ lưu metadata, không lưu full response

## 🚨 Troubleshooting

### Activities không được log

1. **Kiểm tra user đã đăng nhập chưa:**
   ```bash
   GET /auth/me
   ```

2. **Kiểm tra endpoint có bị exclude không:**
   - Xem danh sách `EXCLUDED_PATHS` trong `activity_middleware.py`

3. **Kiểm tra database:**
   ```sql
   SELECT * FROM activity_logs ORDER BY created_at DESC LIMIT 10;
   ```

4. **Kiểm tra logs:**
   - Xem backend logs để tìm lỗi logging

### Performance Issues

Nếu có quá nhiều activities:
- Tạo indexes (đã có sẵn)
- Xóa activities cũ định kỳ
- Sử dụng pagination khi query

## 📝 Best Practices

1. **Regular Cleanup:**
   ```sql
   -- Xóa activities cũ hơn 90 ngày
   DELETE FROM activity_logs 
   WHERE created_at < DATE_SUB(NOW(), INTERVAL 90 DAY);
   ```

2. **Monitoring:**
   - Theo dõi số lượng activities
   - Alert nếu có spike bất thường
   - Review activities định kỳ

3. **Privacy:**
   - Không log sensitive data
   - Tuân thủ GDPR/privacy regulations
   - Cho phép user xóa activities của mình (future feature)

## 🎯 Future Enhancements

- [ ] Export activities to CSV/JSON
- [ ] Activity filtering UI
- [ ] Real-time activity feed
- [ ] Activity alerts (unusual patterns)
- [ ] User activity dashboard
- [ ] Activity retention policies
- [ ] Activity anonymization

---

**Hệ thống Activity Logging đã sẵn sàng sử dụng!** 🎉

