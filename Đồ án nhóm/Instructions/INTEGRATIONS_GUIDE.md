# Tích Hợp Nền Tảng (Shopee, TikTok, Facebook) & Cấu Hình Hệ Thống

Tài liệu này hướng dẫn bạn cấu hình backend, proxy, khóa API, và cách chạy/call các API để thu thập dữ liệu và phân tích.

## 1) Biến môi trường quan trọng

- DATABASE_URL: Chuỗi kết nối SQL Server
  - Ví dụ: `mssql+pyodbc://USER:PASS@HOST:1433/DB?driver=ODBC+Driver+17+for+SQL+Server`
- REDIS_URL: Dùng hàng đợi RQ (tùy chọn)
  - Ví dụ: `redis://localhost:6379/0`
- API_KEY: Nếu đặt, mọi request cần header `x-api-key: <API_KEY>`
- JWT_SECRET: Bí mật JWT cho đăng nhập
- SHOP_OWNER_EMAILS: Danh sách email shop-owner, phân quyền UI (ví dụ: `a@shop.com,b@shop.com`)
- PROXY_LIST: Danh sách proxy xoay vòng cho crawler, dạng `http://user:pass@ip:port,http://ip2:port2`
- FACEBOOK_ACCESS_TOKEN: Token Graph API (nếu crawl Facebook bằng API chính thức)

## 2) Chạy Backend

```bash
python "Đồ án nhóm/backend/app_api.py"
```

Kiểm tra health:

```bash
curl http://localhost:8000/health
```

## 3) Mô hình đã train & phân tích cảm xúc

Đặt checkpoint/artefacts tại `Đồ án nhóm/AI_models/outputs/`:
- `best_phobert.pt`
- `best_bilstm.pt`
- `tfidf_vectorizer.pkl`
- `logreg_model.pkl`

API phân tích:

```bash
POST /sentiment
{ "text": "Sản phẩm tốt", "engine": "phobert" }  # hoặc "bilstm" | "sklearn"
```

Kết quả có trường `verdict`: "đánh giá tốt" | "đánh giá chưa tốt".

## 4) Chatbot & RAG

- Nếu chưa có index, backend tự xây từ 200 khiếu nại gần nhất khi lần đầu chat.
- Fallback: nếu không có dữ liệu, chatbot sẽ trả lời lịch sự dựa trên generator.

Endpoints:
- `POST /rag/index` (tạo index)
- `POST /rag/search`
- `POST /rag/chat`

## 5) Crawlers

Hiện có 3 nền tảng:
- Facebook: Ưu tiên Graph API (cần `FACEBOOK_ACCESS_TOKEN`). Web scraping chỉ demo.
- Shopee: Crawl ratings, cố gắng lấy media_urls. Có thể cần proxy.
- TikTok: Demo; bản production cần API chính thức.

Proxy:
- Đặt `PROXY_LIST` để bật xoay vòng proxy.

Phân tích nhanh theo nền tảng:

```bash
POST /platform/analyze
{ "platform": "shopee", "product_id": "123456", "engine": "phobert" }
```

Trả về: tổng số, avg_rating (nếu có), counts cảm xúc, danh sách items kèm media_urls.

## 6) Quản lý dữ liệu đa nền tảng (UI)

- Trang “Quản lý nền tảng” có cấu hình crawl (demo). Để xem nhanh kết quả, dùng Dashboard (chế độ chủ shop) hoặc endpoint `/platform/analyze`.
- Với môi trường production, khuyến nghị dùng hàng đợi RQ + Redis và worker để crawl ở background.

## 7) Đăng nhập & phân quyền

- API:
  - `POST /auth/register` { email, password }
  - `POST /auth/token` (form `username`, `password`)
  - `GET /auth/me` trả về role: `admin` | `shop_owner` | `user`
- Frontend tự động gắn `Authorization: Bearer <token>` vào request nếu đã đăng nhập.
- Đặt `SHOP_OWNER_EMAILS` để phân quyền hiển thị UI cho chủ shop.

## 8) Kết nối với Shopee & TikTok Shop chính thức

Shopee:
- Đăng ký tài khoản nhà phát triển Shopee Open Platform, tạo app, lấy credentials.
- Sử dụng API `GetItemDetail`, `GetShopInfo`, `GetProductReview` (tùy khu vực).
- Backend: thay thế đoạn demo trong `backend/crawlers.py/ShopeeCrawler` bằng call đến các endpoint chính thức, truyền auth/ký request đúng chuẩn.
- Một số khu vực Shopee giới hạn API công khai; xem tài liệu theo vùng.

TikTok Shop:
- Cần đăng ký TikTok Shop Partner/Developer, lấy app key/secret, token.
- Sử dụng API `Order`, `Product`, `Review/Comment` (nếu được cấp).
- Backend: thay thế `TikTokCrawler` demo bằng SDK/API chính thức. Yêu cầu xác thực OAuth và rate-limit.

Lưu ý pháp lý:
- Luôn tuân thủ điều khoản sử dụng, robots.txt, và luật liên quan khi crawl/scrape.
- Sử dụng proxy/rotation hợp pháp; tôn trọng rate-limit.

## 9) Lộ trình nâng cấp

- Thêm worker (RQ) thực hiện crawl nền, API kiểm tra trạng thái jobs.
- Gắn SDK chính thức Shopee/TikTok vào `crawlers.py`.
- Bổ sung màn hình quản lý kho dữ liệu, lọc theo nền tảng, sản phẩm, thời gian.


