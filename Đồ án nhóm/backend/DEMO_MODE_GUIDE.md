# Hướng Dẫn Demo Mode Cho Shopee Phân Tích

## Tổng Quan

Demo Mode cho phép bạn sử dụng **demo data phong phú và thực tế** để demo đầy đủ tính năng phân tích Shopee trước khi có Official API.

## Tính Năng Demo Data

✅ **100+ reviews đa dạng** với:
- Ratings phân bố thực tế (70% positive, 20% neutral, 10% negative)
- Reviews bằng tiếng Việt tự nhiên
- Timestamps trong 90 ngày gần đây
- Usernames đa dạng
- **30% reviews có images** (ảnh sản phẩm)
- **10% reviews có videos** (video review)
- Media URLs theo format Shopee CDN

## Kích Hoạt Demo Mode

### Cách 1: Set Environment Variable

Thêm vào file `.env`:

```env
# Enable demo mode - sẽ tự động dùng demo data thay vì crawl
SHOPEE_USE_DEMO_DATA=true
```

### Cách 2: Disable Tất Cả Crawling Methods

Tắt Playwright và API methods để force demo mode:

```env
SHOPEE_USE_DEMO_DATA=true
SHOPEE_USE_PLAYWRIGHT=false
SHOPEE_USE_MOBILE_API=false
```

## Restart Backend

Sau khi thêm vào `.env`, restart backend:

```bash
python -m backend.app_api
```

## Test Demo Mode

Gửi request đến `/shopee/analyze` với bất kỳ Shopee URL nào:

```bash
POST /shopee/analyze
{
  "product_url": "https://shopee.vn/product-i.123456.789012",
  "limit": 100
}
```

Bạn sẽ thấy trong log:
```
SHOPEE CRAWLER: Demo Mode Enabled - Using Enhanced Demo Data
✓ Generated 100 demo reviews for presentation
```

## Kết Quả Demo Data

Demo data sẽ có:
- **Phân bố ratings**: 5 sao (50%), 4 sao (20%), 3 sao (15%), 2 sao (10%), 1 sao (5%)
- **Sentiment phân tích**: Tự động phân tích bằng PhoBERT model
- **Media**: Images và videos theo tỷ lệ thực tế
- **Timestamps**: Reviews trong 90 ngày gần đây
- **Usernames**: Đa dạng tên người Việt

## Tính Năng Được Demo

Với demo data, bạn có thể demo đầy đủ:

1. ✅ **Phân tích sentiment** - Positive/Negative với PhoBERT
2. ✅ **Rating distribution** - Biểu đồ phân bố sao
3. ✅ **Sentiment by rating** - Phân tích cảm xúc theo từng mức sao
4. ✅ **Media analysis** - Reviews có ảnh/video
5. ✅ **Statistics** - Average rating, total reviews, etc.
6. ✅ **Review listing** - Hiển thị tất cả reviews với sentiment
7. ✅ **Charts & Visualizations** - Pie charts, histograms, etc.

## So Sánh Demo vs Real Data

| Feature | Demo Data | Real Data (Khi có API) |
|---------|-----------|------------------------|
| Số lượng reviews | ✅ Có thể tạo nhiều (100-1000+) | ✅ Tùy sản phẩm |
| Phân bố ratings | ✅ Thực tế (70% pos, 10% neg) | ✅ Theo thực tế |
| Sentiment analysis | ✅ Hoạt động đầy đủ | ✅ Hoạt động đầy đủ |
| Images/Videos | ✅ 30% có images, 10% có videos | ✅ Theo thực tế |
| Timestamps | ✅ Random trong 90 ngày | ✅ Thời gian thật |

## Demo Script

Bạn có thể test demo data bằng cách:

```python
from backend.demo_data import generate_demo_shopee_reviews

# Generate 100 demo reviews
reviews = generate_demo_shopee_reviews(
    product_id="123456",
    shop_id="289702258",
    limit=100
)

print(f"Generated {len(reviews)} reviews")
print(f"Ratings: {[r['rating'] for r in reviews]}")
print(f"With images: {sum(1 for r in reviews if r['has_images'])}")
print(f"With videos: {sum(1 for r in reviews if r['has_videos'])}")
```

## Tips Cho Demo

1. **Tăng limit** để có nhiều reviews: `limit: 200` hoặc `500`
2. **Kiểm tra sentiment** - demo data có mix cả positive và negative
3. **Show media** - có reviews có images/videos để demo tính năng media
4. **Charts** - demo data có phân bố đẹp cho charts

## Tắt Demo Mode

Khi đã có Official API, tắt demo mode:

```env
SHOPEE_USE_DEMO_DATA=false
```

Sau đó hệ thống sẽ tự động dùng Official API.

## Kết Luận

Demo Mode là giải pháp hoàn hảo để demo đầy đủ tính năng trước khi có Official API. Demo data phong phú, thực tế và đầy đủ để showcase toàn bộ khả năng của hệ thống.

