# 🎯 Hướng Dẫn Bật Demo Mode Cho Shopee

## Vì Sao Cần Demo Mode?

Vì Shopee có bot detection mạnh (403 Forbidden), demo mode cho phép bạn:
- ✅ Demo đầy đủ tính năng phân tích Shopee
- ✅ Hiển thị reviews, ratings, images, videos
- ✅ Phân tích sentiment với PhoBERT
- ✅ Tạo charts và visualizations
- ✅ Trình diễn cho hội đồng trước khi có Official API

## Cách Bật Demo Mode

### Bước 1: Thêm vào file `.env`

Mở file `Đồ án nhóm/backend/.env` và thêm dòng:

```env
SHOPEE_USE_DEMO_DATA=true
```

### Bước 2: Restart Backend

```bash
# Stop backend hiện tại (Ctrl+C)
# Sau đó chạy lại:
python -m backend.app_api
```

### Bước 3: Test Demo Mode

Gửi request đến `/shopee/analyze` với bất kỳ Shopee URL:

```bash
POST http://localhost:8000/shopee/analyze
{
  "product_url": "https://shopee.vn/product-i.123456.789012",
  "limit": 100
}
```

## Kết Quả

Bạn sẽ nhận được:
- ✅ **100 reviews đa dạng** (có thể tăng limit)
- ✅ **Ratings phân bố thực tế**: 70% positive (4-5 sao), 20% neutral (3 sao), 10% negative (1-2 sao)
- ✅ **30% reviews có images**
- ✅ **10% reviews có videos**
- ✅ **Sentiment analysis** tự động với PhoBERT
- ✅ **Charts & statistics** đầy đủ

## Demo Data Features

### Ratings Distribution
- ⭐⭐⭐⭐⭐ (5 sao): 50%
- ⭐⭐⭐⭐ (4 sao): 20%
- ⭐⭐⭐ (3 sao): 15%
- ⭐⭐ (2 sao): 10%
- ⭐ (1 sao): 5%

### Reviews Content
- Reviews bằng tiếng Việt tự nhiên
- Mix cả positive và negative
- Timestamps trong 90 ngày gần đây
- Usernames đa dạng

### Media
- 30% reviews có images (1-3 ảnh)
- 10% reviews có videos (1-2 videos)
- URLs theo format Shopee CDN

## Tính Năng Có Thể Demo

Với demo data, bạn có thể demo:

1. ✅ **Product Analysis** - Phân tích sản phẩm với sentiment
2. ✅ **Review Listing** - Hiển thị tất cả reviews
3. ✅ **Sentiment Distribution** - Pie chart positive/negative
4. ✅ **Rating Distribution** - Histogram ratings
5. ✅ **Media Gallery** - Reviews có images/videos
6. ✅ **Statistics** - Average rating, total reviews
7. ✅ **Sentiment by Rating** - Phân tích sentiment theo từng mức sao
8. ✅ **Time-based Analysis** - Reviews theo thời gian

## Tắt Demo Mode

Khi đã có Official API, tắt demo mode:

```env
SHOPEE_USE_DEMO_DATA=false
```

## Troubleshooting

### Demo mode không hoạt động?
1. Kiểm tra `.env` file có `SHOPEE_USE_DEMO_DATA=true` không
2. Restart backend sau khi thay đổi `.env`
3. Kiểm tra log có thấy "Demo Mode Enabled" không

### Muốn nhiều reviews hơn?
Tăng `limit` trong request:
```json
{
  "product_url": "...",
  "limit": 500  // Tạo 500 reviews
}
```

## Quick Start

1. Thêm `SHOPEE_USE_DEMO_DATA=true` vào `.env`
2. Restart backend
3. Test với bất kỳ Shopee URL
4. Enjoy demo! 🎉

