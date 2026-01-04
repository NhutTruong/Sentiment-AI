# Hướng Dẫn Crawl Đánh Giá Sản Phẩm Shopee

## Tổng Quan

Hệ thống cho phép bạn nhập URL sản phẩm Shopee bất kỳ và tự động lấy về:
- ✅ **Tất cả bình luận/reviews** của sản phẩm
- ✅ **Số sao đánh giá** (1-5 sao) và phân bố ratings
- ✅ **Ảnh** từ reviews (image_urls)
- ✅ **Video** từ reviews (video_urls)
- ✅ **Phân tích cảm xúc** bằng AI PhoBERT (tích cực/tiêu cực)
- ✅ **Thống kê chi tiết**: avg rating, rating distribution, sentiment analysis

## Cách Sử Dụng

### 1. Qua Giao Diện Web (Frontend)

1. Truy cập trang **"Phân Tích Shopee"** (Shopee Analysis)
2. Nhập URL sản phẩm Shopee vào ô input
   - Ví dụ: `https://shopee.vn/product-name-i.123456.7890123`
   - Hoặc: `https://shopee.vn/product/123456/7890123`
3. Chọn số lượng reviews tối đa muốn lấy (50-1000, mặc định: 500)
4. Nhấn nút **"Phân Tích Ngay"**
5. Hệ thống sẽ:
   - Parse URL để lấy `shop_id` và `item_id`
   - Crawl tất cả reviews từ Shopee public API
   - Phân tích sentiment bằng PhoBERT
   - Hiển thị kết quả với charts và thống kê

### 2. Qua API Endpoint

#### Endpoint Chính: `/shopee/analyze`

```bash
POST /shopee/analyze
Content-Type: application/json
# x-api-key: <your_api_key>  # CHỈ CẦN NẾU đã set biến môi trường API_KEY

{
  "product_url": "https://shopee.vn/product-name-i.123456.7890123",
  "limit": 500,  # Số lượng reviews tối đa (optional, default: 500)
  "engine": "phobert"  # hoặc "bilstm", "sklearn" (optional, default: "phobert")
}
```

**Lưu ý về API Key:**
- Nếu **KHÔNG** set biến môi trường `API_KEY` → **KHÔNG CẦN** header `x-api-key`
- Nếu **CÓ** set biến môi trường `API_KEY` → **BẮT BUỘC** phải có header `x-api-key` với giá trị đúng

**Response:**
```json
{
  "product_url": "https://shopee.vn/...",
  "shop_id": "123456",
  "item_id": "7890123",
  "total_reviews": 500,
  "reviews_with_comments": 450,
  "reviews_with_media": 380,
  "reviews_with_images": 350,
  "reviews_with_videos": 30,
  "total_images": 520,
  "total_videos": 35,
  "avg_rating": 4.5,
  "rating_distribution": {
    "1": 10,
    "2": 20,
    "3": 50,
    "4": 150,
    "5": 270
  },
  "sentiment_counts": {
    "positive": 380,
    "negative": 70,
    "neutral": 50
  },
  "sentiment_percentages": {
    "positive": 76.0,
    "negative": 14.0,
    "neutral": 10.0
  },
  "sentiment_by_rating": {
    "positive": {"1": 0, "2": 2, "3": 15, "4": 120, "5": 243},
    "negative": {"1": 8, "2": 18, "3": 35, "4": 9, "0": 0}
  },
  "engine": "phobert",
  "items": [
    {
      "id": "user_123",
      "username": "Nguyễn Văn A",
      "text": "Sản phẩm rất tốt, tôi rất hài lòng",
      "rating": 5,
      "created_time": "2024-01-15T10:30:00",
      "media_urls": ["https://cf.shopee.vn/file/abc123.jpg"],
      "image_urls": ["https://cf.shopee.vn/file/abc123.jpg"],
      "video_urls": [],
      "has_comment": true,
      "has_media": true,
      "has_images": true,
      "has_videos": false,
      "sentiment_label": "POSITIVE",
      "sentiment_score": 0.95
    },
    // ... more reviews
  ]
}
```

#### Các Endpoint Khác

**Lấy chỉ comments:**
```bash
GET /shopee/{item_id}/comments?shop_id={shop_id}&limit=1000
```

**Lấy chỉ images:**
```bash
GET /shopee/{item_id}/images?shop_id={shop_id}&limit=1000
```

## Cấu Trúc Dữ Liệu Reviews

Mỗi review chứa:

| Field | Mô tả | Ví dụ |
|-------|-------|-------|
| `id` | ID của review/user | "user_123" |
| `username` | Tên người đánh giá | "Nguyễn Văn A" |
| `text` | Nội dung bình luận | "Sản phẩm rất tốt..." |
| `rating` | Số sao (1-5) | 5 |
| `created_time` | Thời gian đánh giá | "2024-01-15T10:30:00" |
| `media_urls` | Tất cả media (ảnh + video) | ["https://cf.shopee.vn/file/..."] |
| `image_urls` | Chỉ ảnh | ["https://cf.shopee.vn/file/..."] |
| `video_urls` | Chỉ video | ["https://cf.shopee.vn/file/..."] |
| `has_comment` | Có bình luận không | true/false |
| `has_media` | Có media không | true/false |
| `has_images` | Có ảnh không | true/false |
| `has_videos` | Có video không | true/false |
| `sentiment_label` | Nhãn cảm xúc | "POSITIVE", "NEGATIVE", "NEUTRAL" |
| `sentiment_score` | Độ tin cậy | 0.95 (0.0-1.0) |

## Tính Năng Hiển Thị

### Trên Giao Diện Web

1. **Summary Cards**: Tổng số reviews, avg rating, số reviews có bình luận, có media
2. **Rating Distribution Chart**: Biểu đồ phân bố số sao (1-5)
3. **Sentiment Analysis Chart**: Biểu đồ phân tích cảm xúc (tích cực/tiêu cực/trung tính)
4. **Sentiment by Rating Chart**: Cảm xúc theo từng mức sao
5. **Danh sách Reviews**: 
   - Hiển thị text, rating, username, created_time
   - Hiển thị ảnh/video nếu có
   - Hiển thị sentiment label và score
6. **Filter & Search**: Lọc theo sentiment, rating, text
7. **Download Report**: Tải xuống báo cáo JSON

### Xem Chi Tiết

- **Click vào card "Có Bình Luận"**: Xem tất cả reviews có text
- **Click vào card "Có Media"**: Xem tất cả reviews có ảnh/video
- **Hover vào ảnh**: Xem preview lớn hơn

## Lưu Ý

1. **API Key (Tùy chọn)**:
   - Mặc định: **KHÔNG CẦN** API key để sử dụng
   - Chỉ cần API key nếu bạn đã set biến môi trường `API_KEY` trong backend
   - Để bảo mật, bạn có thể set `API_KEY` trong `.env` hoặc environment variables
   - Nếu không set `API_KEY`, có thể gọi API trực tiếp mà không cần header

2. **Rate Limiting**: 
   - Hệ thống có rate limiting để tránh bị block
   - Khuyến nghị: không crawl quá nhanh, giữ khoảng cách giữa các request

2. **Giới Hạn Reviews**:
   - Mặc định crawl tối đa 500 reviews
   - Có thể tăng lên 1000 nếu cần
   - Shopee API thường trả về tối đa ~1000 reviews mới nhất

3. **Proxy** (Tùy chọn):
   - Có thể cấu hình proxy qua biến môi trường `PROXY_LIST`
   - Format: `http://user:pass@ip:port,http://ip2:port2`

4. **URL Format**:
   - Hệ thống tự động parse các format URL khác nhau của Shopee
   - Ví dụ:
     - `https://shopee.vn/product-name-i.123456.7890123`
     - `https://shopee.vn/product/123456/7890123`
     - `https://shopee.vn/product-name-i.123456.7890123?x=1&y=2`

5. **Error Handling**:
   - Nếu URL không hợp lệ → trả về lỗi 400
   - Nếu không tìm thấy reviews → trả về lỗi 404
   - Nếu bị rate limit → hệ thống tự động retry với delay

## Ví Dụ Sử Dụng

### Python Script

```python
import requests

url = "http://localhost:8000/shopee/analyze"
headers = {
    "Content-Type": "application/json"
    # "x-api-key": "your_api_key"  # CHỈ CẦN NẾU đã set API_KEY trong backend
}
data = {
    "product_url": "https://shopee.vn/san-pham-tot-i.123456.7890123",
    "limit": 500,
    "engine": "phobert"
}

response = requests.post(url, json=data, headers=headers)
result = response.json()

print(f"Total reviews: {result['total_reviews']}")
print(f"Avg rating: {result['avg_rating']}")
print(f"Positive: {result['sentiment_percentages']['positive']}%")
print(f"Negative: {result['sentiment_percentages']['negative']}%")

# Lấy reviews có video
reviews_with_videos = [
    r for r in result['items'] 
    if r.get('has_videos', False)
]
print(f"Reviews with videos: {len(reviews_with_videos)}")
```

### JavaScript/Frontend

```javascript
import { shopeeAnalyze } from './api'

const result = await shopeeAnalyze(
  'https://shopee.vn/san-pham-tot-i.123456.7890123',
  500,
  'phobert'
)

console.log('Total reviews:', result.total_reviews)
console.log('Avg rating:', result.avg_rating)

// Lấy tất cả ảnh
const allImages = result.items.flatMap(r => r.image_urls || [])
console.log('Total images:', allImages.length)

// Lấy tất cả videos
const allVideos = result.items.flatMap(r => r.video_urls || [])
console.log('Total videos:', allVideos.length)
```

## Tóm Tắt

✅ **Nhập URL sản phẩm Shopee** → Hệ thống tự động:
1. Parse URL để lấy shop_id và item_id
2. Crawl tất cả reviews, ratings, images, videos từ public API
3. Phân tích sentiment bằng AI PhoBERT
4. Trả về dữ liệu đầy đủ với thống kê và charts

🎯 **Kết quả**: Tất cả bình luận, đánh giá sao, ảnh, video của sản phẩm đó!

