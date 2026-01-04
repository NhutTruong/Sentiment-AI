"""
Chương 3: Phân tích và thiết kế hệ thống - Phiên bản nâng cao
Viết lại với phong cách học thuật, phân tích sâu về kiến trúc và thiết kế
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from utils import add_heading, add_paragraph, add_page_break

def create_chapter3_enhanced(document):
    """Tạo Chương 3 với phong cách học thuật và phân tích sâu"""
    add_heading(document, "CHƯƠNG 3: PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG", level=1)
    
    # 3.1 Phân tích yêu cầu hệ thống
    add_heading(document, "3.1. Phân tích yêu cầu hệ thống", level=2)
    
    content_3_1 = """Hệ thống được thiết kế để giải quyết bài toán tích hợp và quản lý thông tin sản phẩm từ nhiều nền tảng thương mại điện tử, đồng thời cung cấp các công cụ hỗ trợ người dùng trong quá trình ra quyết định mua sắm. Việc phân tích yêu cầu được thực hiện dựa trên phương pháp tiếp cận hướng đối tượng và kiến trúc phân tầng.

**3.1.1. Phân tích bài toán**

Bài toán cốt lõi mà hệ thống cần giải quyết là sự phân mảnh thông tin sản phẩm giữa các nền tảng thương mại điện tử. Mỗi nền tảng có cấu trúc dữ liệu, API, và giao thức truy cập riêng biệt, tạo ra rào cản kỹ thuật trong việc so sánh và đánh giá sản phẩm một cách toàn diện. Hệ thống cần thực hiện các nhiệm vụ:

1. **Chuẩn hóa dữ liệu đa nguồn**: Mỗi nền tảng (Shopee, TikTok Shop) có schema dữ liệu khác nhau về cấu trúc, định dạng, và ngữ nghĩa. Hệ thống phải xây dựng một mô hình dữ liệu thống nhất để biểu diễn thông tin sản phẩm từ các nguồn khác nhau.

2. **Xử lý bất đồng bộ và real-time**: Việc cập nhật giá cả, thông tin sản phẩm yêu cầu xử lý bất đồng bộ để không ảnh hưởng đến trải nghiệm người dùng. Hệ thống cần cơ chế background processing để theo dõi và cập nhật thông tin định kỳ.

3. **Phân tích và gợi ý thông minh**: Dựa trên hành vi và lịch sử của người dùng, hệ thống cần đưa ra gợi ý sản phẩm phù hợp, đòi hỏi tích hợp các thuật toán machine learning và xử lý dữ liệu lớn.

**3.1.2. Yêu cầu chức năng (Functional Requirements)**

Các yêu cầu chức năng được phân loại theo từng module nghiệp vụ:

**Module Quản lý Người dùng (User Management)**
- Xác thực và phân quyền: Hệ thống sử dụng JWT (JSON Web Tokens) cho authentication, với cơ chế refresh token để đảm bảo bảo mật. Mật khẩu được hash bằng bcrypt với salt rounds = 12.
- Quản lý session: Tracking đăng nhập, thời gian hoạt động, và địa chỉ IP để phát hiện hoạt động bất thường.

**Module Tìm kiếm và Tích hợp (Search & Integration)**
- Tìm kiếm đa nền tảng: Hệ thống thực hiện parallel API calls đến các nền tảng, sau đó normalize và merge kết quả. Việc này yêu cầu xử lý timeout, retry logic, và error handling cho từng nền tảng.
- Cache strategy: Sử dụng Redis để cache kết quả tìm kiếm trong 5 phút, giảm tải cho API của các nền tảng và cải thiện response time.

**Module Theo dõi Giá cả (Price Tracking)**
- Background job scheduling: Sử dụng Bull queue với Redis để quản lý các job cập nhật giá. Mỗi sản phẩm được theo dõi sẽ có một job được schedule định kỳ (mỗi giờ).
- Notification system: Khi phát hiện thay đổi giá, hệ thống gửi notification qua nhiều kênh (in-app, email) dựa trên preference của người dùng.

**3.1.3. Yêu cầu phi chức năng (Non-Functional Requirements)**

**Hiệu năng (Performance)**
- API response time: P95 < 2 giây cho các endpoint tìm kiếm, P99 < 3 giây.
- Throughput: Hệ thống phải xử lý được ít nhất 1000 requests/phút với 100 concurrent users.
- Database query optimization: Sử dụng indexing trên các cột thường xuyên query (product_id, user_id, created_at), composite indexes cho các query phức tạp.

**Khả năng mở rộng (Scalability)**
- Horizontal scaling: Backend được thiết kế stateless, cho phép scale ngang bằng cách thêm nhiều instances. Load balancer phân phối traffic.
- Database sharding: Dữ liệu có thể được phân chia theo user_id hoặc platform để hỗ trợ scale database.

**Bảo mật (Security)**
- Input validation: Tất cả input từ user được validate bằng Pydantic schemas trước khi xử lý.
- SQL injection prevention: Sử dụng SQLAlchemy ORM với parameterized queries.
- XSS prevention: Sanitize tất cả output trước khi render trên frontend.
- Rate limiting: Giới hạn số lượng requests từ một IP/user để chống DDoS và abuse."""
    
    add_paragraph(document, content_3_1)
    
    # 3.2 Thiết kế cơ sở dữ liệu
    add_heading(document, "3.2. Thiết kế cơ sở dữ liệu", level=2)
    
    content_3_2 = """**3.2.1. Phân tích và lựa chọn công nghệ**

Hệ thống sử dụng SQLAlchemy ORM với PostgreSQL làm database chính. PostgreSQL được chọn vì:
- Hỗ trợ JSON/JSONB cho việc lưu trữ dữ liệu linh hoạt (sentiment_counts, rating_distribution)
- Full-text search capabilities cho tìm kiếm sản phẩm
- ACID compliance đảm bảo tính nhất quán dữ liệu
- Hỗ trợ concurrent access tốt với MVCC (Multi-Version Concurrency Control)

**3.2.2. Mô hình dữ liệu và ERD**

Hệ thống được thiết kế với mô hình dữ liệu quan hệ gồm 15 bảng chính, được tổ chức thành các nhóm chức năng:

**Nhóm quản lý người dùng và bảo mật:**
- **Bảng Users**: Lưu trữ thông tin tài khoản người dùng bao gồm email, mật khẩu đã hash, trạng thái hoạt động, quyền quản trị, thông tin profile (họ tên, số điện thoại, avatar), trạng thái xác thực email, và thời gian đăng nhập cuối cùng. Bảng này có index trên email để tối ưu truy vấn đăng nhập và index trên trạng thái hoạt động để lọc người dùng đang hoạt động.

- **Bảng UserSessions**: Quản lý các phiên đăng nhập đang hoạt động, lưu trữ token JWT, địa chỉ IP, user agent, và thời gian hết hạn. Cho phép quản lý nhiều thiết bị đăng nhập đồng thời và hỗ trợ tính năng đăng xuất từ xa.

- **Bảng ApiKeys**: Lưu trữ các API key cho truy cập lập trình, với cơ chế hash để bảo mật, prefix để hiển thị, và thời gian hết hạn. Hỗ trợ quản lý nhiều key cho mỗi người dùng.

- **Bảng SecurityEvents**: Ghi nhận các sự kiện bảo mật như đăng nhập thất bại, thay đổi mật khẩu, kích hoạt 2FA, với thông tin IP và user agent để phân tích bảo mật.

**Nhóm phân tích và lịch sử:**
- **Bảng SentimentHistory**: Lưu trữ toàn bộ lịch sử phân tích cảm xúc của người dùng, bao gồm văn bản gốc, nhãn cảm xúc, điểm số, mô hình sử dụng, và dữ liệu kết quả đầy đủ dưới dạng JSON. Bảng này có composite index trên (user_id, created_at) để tối ưu truy vấn lịch sử theo người dùng.

- **Bảng ActivityLogs**: Ghi nhận mọi hoạt động của người dùng trên hệ thống, bao gồm loại hoạt động, endpoint, phương thức HTTP, dữ liệu request, status code, IP address, user agent, và thời gian xử lý. Hỗ trợ audit trail và phân tích hành vi người dùng.

- **Bảng ProductSnapshots**: Lưu trữ snapshot của sản phẩm tại các thời điểm khác nhau, cho phép theo dõi lịch sử thay đổi giá cả và đánh giá. Sử dụng kiểu dữ liệu JSONB để lưu trữ dữ liệu phân tích linh hoạt như phân phối cảm xúc, phân phối đánh giá, và dữ liệu phân tích đầy đủ. Có GIN index trên các cột JSONB để hỗ trợ truy vấn hiệu quả.

**Nhóm hỗ trợ mua sắm:**
- **Bảng ShoppingArticles**: Lưu trữ các bài viết từ các nguồn tin cậy về mua sắm, bao gồm tiêu đề, tóm tắt, nội dung đầy đủ, URL nguồn, danh mục, ngày xuất bản, và số lượt xem. Hỗ trợ tìm kiếm và lọc theo danh mục và nguồn.

- **Bảng ShoppingTips**: Lưu trữ các mẹo mua sắm ngắn gọn, có thể hành động, được phân loại theo danh mục và có độ ưu tiên để sắp xếp hiển thị.

- **Bảng KnowledgeArticles**: Lưu trữ các bài viết kiến thức dài hơn như hướng dẫn, đánh giá, case study, với hỗ trợ tags, lượt thích, và tính năng nổi bật.

**Nhóm thông báo và tùy chọn:**
- **Bảng Notifications**: Hệ thống thông báo persistent cho người dùng, hỗ trợ nhiều loại thông báo (alert, info, success, warning, error), trạng thái đã đọc, và URL hành động.

- **Bảng NotificationPreferences**: Lưu trữ tùy chọn thông báo của người dùng, cho phép bật/tắt thông báo email và push cho từng loại sự kiện.

**Nhóm xuất dữ liệu:**
- **Bảng ExportTemplates**: Lưu trữ các mẫu xuất dữ liệu đã lưu của người dùng, bao gồm định dạng, các trường được chọn, và bộ lọc.

- **Bảng ScheduledExports**: Quản lý các tác vụ xuất dữ liệu theo lịch, sử dụng biểu thức cron để định nghĩa lịch trình.

**Quan hệ giữa các bảng:**
Hệ thống sử dụng foreign key constraints để đảm bảo tính toàn vẹn tham chiếu. Các quan hệ chính bao gồm: SentimentHistory, ActivityLogs, Notifications, UserSessions đều tham chiếu đến Users với CASCADE delete để đảm bảo dữ liệu nhất quán khi người dùng bị xóa. Các bảng ShoppingTips và KnowledgeArticles có quan hệ tùy chọn với Users để lưu thông tin người tạo (admin).

Việc sử dụng JSONB trong các bảng như ProductSnapshots và SentimentHistory cho phép lưu trữ cấu trúc dữ liệu linh hoạt mà không cần thay đổi schema, đồng thời hỗ trợ truy vấn hiệu quả với GIN indexes và nested queries trên dữ liệu JSON.

**3.2.3. Quan hệ giữa các bảng và Foreign Key Constraints**

Hệ thống sử dụng foreign key constraints để đảm bảo referential integrity:

- `sentiment_history.user_id` → `users.id` với CASCADE delete: Khi user bị xóa, tất cả lịch sử của user cũng bị xóa.
- `activity_logs.user_id` → `users.id`: Tracking hoạt động của user.
- `notifications.user_id` → `users.id`: Quản lý thông báo.

**3.2.4. Indexing Strategy**

Indexing được thiết kế dựa trên query patterns để tối ưu hiệu năng truy vấn:

1. **Primary indexes**: Trên các cột primary key (tự động tạo bởi database), đảm bảo truy vấn theo ID nhanh chóng.

2. **Foreign key indexes**: Trên tất cả các foreign key để tăng tốc JOIN operations và kiểm tra referential integrity. Ví dụ: index trên `sentiment_history.user_id` giúp truy vấn lịch sử của một user nhanh hơn.

3. **Composite indexes**: Cho các query phức tạp thường xuyên được sử dụng:
   - `(user_id, created_at DESC)` trên bảng SentimentHistory cho pagination và sorting lịch sử theo người dùng
   - `(platform, created_at DESC)` trên bảng ProductSnapshots cho filtering và sorting theo nền tảng
   - `(user_id, activity_type, created_at)` trên bảng ActivityLogs cho phân tích hoạt động theo loại

4. **GIN indexes**: Trên các cột JSONB (sentiment_counts, rating_distribution, analysis_data) để hỗ trợ truy vấn hiệu quả trên dữ liệu JSON, cho phép tìm kiếm và filter theo các thuộc tính bên trong JSON.

5. **Partial indexes**: Chỉ index các rows thỏa điều kiện để giảm kích thước index và tăng tốc truy vấn. Ví dụ: index trên `users.is_active WHERE is_active = TRUE` để nhanh chóng lấy danh sách người dùng đang hoạt động.

6. **Unique indexes**: Trên các cột cần tính duy nhất như `users.email`, `shopping_articles.source_url` để đảm bảo tính toàn vẹn dữ liệu và tăng tốc kiểm tra duplicate.

**3.2.5. Tổng hợp Cấu trúc Database**

Bảng 3.1 dưới đây tổng hợp các bảng chính trong hệ thống với mục đích và các cột quan trọng:

**Bảng 3.1: Tổng hợp các bảng trong hệ thống**

| Tên bảng | Mục đích | Các cột chính | Quan hệ |
|----------|----------|---------------|---------|
| users | Quản lý tài khoản người dùng | id, email, hashed_password, is_admin, full_name, last_login | - |
| user_sessions | Quản lý phiên đăng nhập | id, user_id, token, ip_address, expires_at | → users |
| api_keys | Quản lý API keys | id, user_id, key_hash, key_prefix, expires_at | → users |
| security_events | Ghi nhận sự kiện bảo mật | id, user_id, event_type, ip_address, details | → users |
| sentiment_history | Lịch sử phân tích cảm xúc | id, user_id, text, label, score, engine, result_data | → users |
| activity_logs | Ghi nhận hoạt động người dùng | id, user_id, activity_type, endpoint, duration_ms | → users |
| product_snapshots | Snapshot sản phẩm theo thời gian | id, product_url, platform, sentiment_counts (JSONB), rating_distribution (JSONB) | - |
| shopping_articles | Bài viết hỗ trợ mua sắm | id, title, content, source_url, category, view_count | - |
| shopping_tips | Mẹo mua sắm | id, title, content, category, priority, created_by | → users (optional) |
| knowledge_articles | Bài viết kiến thức | id, title, content, category, tags, view_count, created_by | → users (optional) |
| notifications | Thông báo cho người dùng | id, user_id, type, title, message, read, action_url | → users |
| notification_preferences | Tùy chọn thông báo | id, user_id, email_enabled, push_enabled, preferences | → users |
| export_templates | Mẫu xuất dữ liệu | id, user_id, name, format, fields, filters | → users |
| scheduled_exports | Xuất dữ liệu theo lịch | id, user_id, template_id, schedule, enabled | → users, → export_templates |

Các bảng được thiết kế với nguyên tắc normalization để tránh dữ liệu trùng lặp và đảm bảo tính nhất quán. Việc sử dụng JSONB trong một số bảng (ProductSnapshots, SentimentHistory) cho phép lưu trữ dữ liệu linh hoạt mà không vi phạm nguyên tắc normalization, đồng thời hỗ trợ truy vấn hiệu quả với GIN indexes."""
    
    add_paragraph(document, content_3_2)
    
    # 3.3 Thiết kế API và Backend Architecture
    add_heading(document, "3.3. Thiết kế API và Kiến trúc Backend", level=2)
    
    content_3_3 = """**3.3.1. Kiến trúc Backend**

Hệ thống backend được xây dựng trên FastAPI framework, một framework hiện đại cho Python với các đặc điểm:
- Async/await support: Cho phép xử lý concurrent requests hiệu quả
- Automatic API documentation: OpenAPI/Swagger docs tự động generate
- Type hints và Pydantic: Đảm bảo type safety và validation

**Cấu trúc thư mục backend:**

```
backend/
├── app_api.py              # FastAPI application entry point
├── models.py               # SQLAlchemy ORM models
├── schemas.py              # Pydantic schemas for validation
├── db.py                   # Database connection và session management
├── auth.py                 # Authentication và authorization
├── shopping_endpoints.py   # Shopping support endpoints
├── shopping_support.py     # Business logic cho shopping
├── ai_utils.py             # AI/ML utilities (PhoBERT, sentiment analysis)
├── crawlers.py             # Web crawlers cho các nền tảng
├── recommendation_engine.py # Recommendation algorithms
└── middleware.py           # Custom middleware (logging, error handling)
```

**3.3.2. API Design Principles**

Hệ thống tuân theo RESTful API design principles:

1. **Resource-based URLs**: 
   - `/api/products/{id}` thay vì `/api/getProduct?id={id}`
   - `/api/users/{id}/favorites` cho nested resources

2. **HTTP Methods**:
   - GET: Retrieve resources (idempotent)
   - POST: Create new resources
   - PUT: Full update (idempotent)
   - PATCH: Partial update
   - DELETE: Remove resources (idempotent)

3. **Status Codes**:
   - 200 OK: Successful GET, PUT, PATCH
   - 201 Created: Successful POST
   - 204 No Content: Successful DELETE
   - 400 Bad Request: Invalid input
   - 401 Unauthorized: Missing/invalid authentication
   - 403 Forbidden: Insufficient permissions
   - 404 Not Found: Resource doesn't exist
   - 500 Internal Server Error: Server error

**3.3.3. Kiến trúc API và Endpoints**

Hệ thống API được tổ chức theo mô hình RESTful với các nhóm endpoint chính:

**Nhóm Authentication và Authorization (`/api/auth`):**
- **POST /api/auth/register**: Đăng ký tài khoản mới. Hệ thống thực hiện validation email format và độ mạnh mật khẩu (tối thiểu 6 ký tự), kiểm tra tính duy nhất của email trong database, hash mật khẩu bằng bcrypt với 12 rounds, tạo bản ghi người dùng, ghi log sự kiện đăng ký, và trả về thông tin người dùng (không bao gồm mật khẩu).

- **POST /api/auth/token**: Đăng nhập và nhận JWT token. Quy trình bao gồm truy vấn người dùng theo email, xác thực mật khẩu bằng bcrypt, tạo JWT token với payload chứa user_id, email, thời gian hết hạn và thời gian phát hành, cập nhật timestamp đăng nhập cuối cùng, ghi log hoạt động đăng nhập kèm địa chỉ IP, và trả về token JWT.

- **GET /api/auth/me**: Lấy thông tin người dùng hiện tại từ JWT token, sử dụng dependency injection của FastAPI để tự động xác thực token và trích xuất thông tin người dùng.

**Nhóm Phân tích Cảm xúc (`/api/sentiment`):**
- **POST /api/sentiment**: Phân tích cảm xúc của văn bản tiếng Việt. Hỗ trợ nhiều engine (PhoBERT, BiLSTM, TF-IDF), với caching để tối ưu hiệu năng. Kết quả bao gồm nhãn cảm xúc, điểm số, mức độ tin cậy, và được lưu vào lịch sử nếu người dùng đã đăng nhập.

- **POST /api/analysis/advanced**: Phân tích nâng cao hàng loạt với nhiều tính năng: phân tích cảm xúc, topic modeling, trích xuất từ khóa, đánh giá độ khẩn cấp, phát hiện hate speech và sarcasm, tóm tắt văn bản. Hỗ trợ xử lý song song để tối ưu hiệu năng với batch lớn.

**Nhóm Hỗ trợ Mua sắm (`/api/shopping`):**
- **GET /api/shopping/articles**: Lấy danh sách bài viết với hỗ trợ lọc theo danh mục, nguồn, và phân trang. Quy trình xử lý bao gồm parse query parameters, xây dựng truy vấn SQLAlchemy với filters, áp dụng phân trang, thực thi truy vấn với eager loading để tránh vấn đề N+1, serialize kết quả bằng Pydantic schemas, và trả về response có phân trang.

- **GET /api/shopping/tips**: Lấy danh sách mẹo mua sắm, được sắp xếp theo độ ưu tiên và danh mục.

- **GET /api/shopping/knowledge**: Lấy danh sách bài viết kiến thức với hỗ trợ tìm kiếm full-text và lọc theo tags.

**Nhóm Phân tích Sản phẩm (`/api/shopee`):**
- **POST /api/shopee/analyze**: Phân tích đánh giá sản phẩm Shopee từ URL sản phẩm. Hệ thống crawl tất cả đánh giá, hình ảnh, và video, sau đó phân tích cảm xúc từng đánh giá bằng mô hình PhoBERT đã được huấn luyện. Kết quả bao gồm thống kê tổng hợp, phân phối cảm xúc, phân phối đánh giá, và khuyến nghị mua hàng. Kết quả được cache trong Redis 30 phút để tối ưu hiệu năng.

**Nhóm Chatbot AI (`/api/rag`):**
- **POST /api/rag/chat**: Chatbot với hỗ trợ RAG (Retrieval-Augmented Generation). Hệ thống tìm kiếm ngữ cảnh liên quan từ chỉ mục RAG, sau đó gửi ngữ cảnh và câu hỏi đến AI provider (OpenAI, Google Gemini, hoặc mô hình local). Hỗ trợ lịch sử hội thoại để duy trì ngữ cảnh, và cache kết quả cho các câu hỏi đơn giản.

**Nhóm Quản lý Lịch sử (`/api/history`):**
- **GET /api/history**: Lấy lịch sử phân tích của người dùng với hỗ trợ lọc theo cảm xúc, mô hình, và khoảng thời gian. Sử dụng composite index để tối ưu truy vấn.

**Nhóm Tìm kiếm (`/api/search`):**
- **GET /api/search**: Tìm kiếm toàn cục trên tất cả loại dữ liệu (lịch sử, sản phẩm, bài viết) với hỗ trợ full-text search và ranking kết quả.

**3.3.4. Middleware và Xử lý Lỗi**

Hệ thống sử dụng kiến trúc middleware để xử lý các tác vụ chung trước và sau khi xử lý request:

**Correlation ID Middleware**: Gán một correlation ID duy nhất cho mỗi request để theo dõi request qua các service và log. Correlation ID được truyền trong header và response, hỗ trợ debugging và monitoring trong môi trường phân tán.

**Request Logging Middleware**: Ghi log tất cả requests với thông tin chi tiết bao gồm phương thức HTTP, đường dẫn, query parameters, địa chỉ IP client, thời gian xử lý, và status code. Hỗ trợ structured logging với JSON format cho dễ dàng tích hợp với các công cụ monitoring như ELK stack hoặc Splunk.

**Security Headers Middleware**: Tự động thêm các security headers vào response để bảo vệ khỏi các lỗ hổng bảo mật phổ biến: X-Content-Type-Options để ngăn MIME type sniffing, X-Frame-Options để chống clickjacking, X-XSS-Protection để kích hoạt XSS filter của trình duyệt, và Content-Security-Policy để kiểm soát tài nguyên được tải.

**UTF-8 Encoding Middleware**: Đảm bảo tất cả responses có charset=utf-8 trong Content-Type header để hiển thị đúng tiếng Việt và các ký tự Unicode khác.

**CORS Middleware**: Cấu hình Cross-Origin Resource Sharing để cho phép frontend từ domain khác truy cập API, với hỗ trợ credentials và các phương thức HTTP cần thiết.

**Error Handling**: Hệ thống sử dụng centralized exception handling với các custom exception classes. Mỗi exception được map đến HTTP status code phù hợp và trả về response JSON có cấu trúc nhất quán với mã lỗi, thông điệp, và thông tin chi tiết (nếu ở môi trường development). Hệ thống log tất cả exceptions với stack trace để hỗ trợ debugging nhưng không expose thông tin nhạy cảm trong response.

**3.3.5. Background Jobs và Task Queue**

Hệ thống sử dụng Redis Queue (RQ) với Redis làm message broker để quản lý các tác vụ nền:

**Price Tracking Jobs**: Được lên lịch mỗi giờ cho mỗi sản phẩm được theo dõi. Quy trình bao gồm fetch giá hiện tại từ API của nền tảng, so sánh với giá đã lưu, lưu lịch sử thay đổi giá, và gửi thông báo nếu phát hiện thay đổi hoặc đạt mức giá mục tiêu. Hỗ trợ retry tự động khi API của nền tảng tạm thời không khả dụng.

**Crawler Jobs**: Lên lịch crawl hàng ngày từ các nguồn tin cậy để cập nhật bài viết hỗ trợ mua sắm. Quy trình bao gồm fetch HTML từ URL, parse và extract nội dung, làm sạch và chuẩn hóa văn bản, lưu vào database với deduplication dựa trên source URL. Hỗ trợ rate limiting để tránh bị chặn bởi các trang web.

**Recommendation Update Jobs**: Cập nhật batch hàng ngày để tính toán lại điểm khuyến nghị dựa trên hành vi người dùng mới. Sử dụng thuật toán collaborative filtering và content-based filtering kết hợp để đưa ra gợi ý chính xác hơn.

**RAG Index Building Jobs**: Xây dựng chỉ mục RAG từ dữ liệu complaints và articles để hỗ trợ chatbot. Quy trình bao gồm embedding văn bản bằng sentence transformers, lưu trữ embeddings trong vector database (FAISS), và tạo metadata index để tìm kiếm nhanh."""
    
    add_paragraph(document, content_3_3)
    
    # 3.4 Bảo mật hệ thống
    add_heading(document, "3.4. Bảo mật hệ thống", level=2)
    
    content_3_4 = """**3.4.1. Xác thực và Phân quyền**

Hệ thống sử dụng JWT (JSON Web Tokens) cho xác thực người dùng. JWT token được tạo với thuật toán HS256, chứa thông tin user_id, email, thời gian phát hành và thời gian hết hạn. Token có thời gian sống 24 giờ, sau đó người dùng cần đăng nhập lại hoặc sử dụng refresh token (nếu được triển khai).

Mật khẩu được hash bằng bcrypt với 12 rounds, đảm bảo an toàn ngay cả khi database bị rò rỉ. Hệ thống tự động truncate mật khẩu dài hơn 72 bytes (giới hạn của bcrypt) trước khi hash để tránh lỗi.

Phân quyền được thực hiện thông qua role-based access control (RBAC) với hai vai trò chính: user thường và admin. Admin có quyền truy cập các endpoint quản lý hệ thống như tạo bài viết, quản lý người dùng, và xem thống kê toàn hệ thống.

**3.4.2. Bảo vệ API**

**Rate Limiting**: Hệ thống áp dụng rate limiting dựa trên Redis để giới hạn số lượng requests từ mỗi IP hoặc user trong một khoảng thời gian. Mặc định cho phép 60 requests/phút với burst 120 requests. Rate limiting giúp bảo vệ hệ thống khỏi DDoS attacks và abuse.

**Input Validation**: Tất cả input từ người dùng được validate bằng Pydantic schemas trước khi xử lý. Pydantic tự động validate kiểu dữ liệu, format, và constraints (như độ dài, pattern). Invalid input sẽ được reject với HTTP 400 Bad Request và thông điệp lỗi rõ ràng.

**SQL Injection Prevention**: Hệ thống sử dụng SQLAlchemy ORM với parameterized queries, loại bỏ hoàn toàn nguy cơ SQL injection. Tất cả truy vấn database đều thông qua ORM, không có raw SQL queries với user input.

**XSS Prevention**: Tất cả output được sanitize trước khi render trên frontend. Hệ thống sử dụng template engine tự động escape HTML, và có whitelist cho phép một số HTML tags an toàn trong nội dung bài viết.

**CSRF Protection**: Các request state-changing (POST, PUT, DELETE) yêu cầu CSRF token được gửi kèm. Token được generate cho mỗi session và validate trên server.

**3.4.3. Bảo mật Dữ liệu**

**Encryption at Rest**: Dữ liệu nhạy cảm như mật khẩu đã hash, API keys đã hash được lưu trữ trong database. Database connection sử dụng SSL/TLS để mã hóa dữ liệu trong quá trình truyền.

**Session Management**: JWT tokens được lưu trữ an toàn trên client (httpOnly cookies hoặc localStorage với XSS protection). Hệ thống hỗ trợ đăng xuất từ xa bằng cách invalidate token trong database hoặc blacklist.

**Audit Logging**: Tất cả hoạt động quan trọng được ghi log bao gồm đăng nhập, thay đổi mật khẩu, thay đổi quyền, và các thao tác quản trị. Log bao gồm user_id, IP address, user agent, timestamp, và chi tiết hành động để hỗ trợ điều tra sự cố bảo mật.

**3.4.4. Bảo mật Infrastructure**

**Security Headers**: Hệ thống tự động thêm các security headers vào mọi response để bảo vệ khỏi các lỗ hổng phổ biến như clickjacking, MIME type sniffing, và XSS.

**Dependency Management**: Tất cả dependencies được quản lý và cập nhật thường xuyên để patch các lỗ hổng bảo mật đã biết. Hệ thống sử dụng requirements.txt với version pinning để đảm bảo tính nhất quán và có thể audit.

**Environment Variables**: Tất cả secrets như database credentials, JWT secret, API keys được lưu trữ trong environment variables, không hardcode trong source code. File .env được exclude khỏi version control."""
    
    add_paragraph(document, content_3_4)
    
    # 3.5 Tổng hợp Công nghệ Stack
    add_heading(document, "3.5. Tổng hợp Công nghệ và Framework", level=2)
    
    content_3_5_tech = """**3.5.1. Tổng quan Công nghệ Stack**

Hệ thống được xây dựng với kiến trúc hiện đại, sử dụng các công nghệ và framework phổ biến và được cộng đồng hỗ trợ tốt. Việc lựa chọn công nghệ dựa trên các tiêu chí: hiệu năng, khả năng mở rộng, cộng đồng hỗ trợ, tài liệu đầy đủ, và phù hợp với yêu cầu của dự án.

**3.5.2. Backend Technologies**

**Framework và Runtime:**
- **FastAPI**: Framework web hiện đại cho Python, cung cấp hiệu năng cao (tương đương Node.js và Go), tự động generate OpenAPI documentation, type hints và validation với Pydantic, và async/await support cho I/O operations.
- **Python 3.9+**: Ngôn ngữ lập trình chính, được chọn vì ecosystem phong phú cho AI/ML, dễ đọc và maintain, và có nhiều thư viện hỗ trợ.

**Database và ORM:**
- **PostgreSQL**: Database quan hệ chính, được chọn vì ACID compliance, JSONB support cho flexible data, full-text search capabilities, và performance tốt cho complex queries.
- **SQLAlchemy**: ORM framework cho Python, cung cấp abstraction layer cho database operations, migration support với Alembic, và connection pooling.
- **Alembic**: Database migration tool, quản lý schema changes với version control, và hỗ trợ rollback.

**Cache và Queue:**
- **Redis**: In-memory data store, được sử dụng cho caching API responses, session storage, rate limiting, và task queue với RQ (Redis Queue).
- **RQ (Redis Queue)**: Simple job queue cho Python, dễ sử dụng và phù hợp cho background jobs như cập nhật giá cả.

**Authentication và Security:**
- **JWT (python-jose)**: JSON Web Tokens cho stateless authentication, không cần lưu session trên server.
- **bcrypt (passlib)**: Password hashing algorithm, an toàn và được khuyến nghị cho production.
- **Pydantic**: Data validation và settings management, đảm bảo type safety và input validation.

**3.5.3. Frontend Technologies**

**Framework và Build Tools:**
- **React 18**: UI library phổ biến nhất, component-based architecture, virtual DOM cho performance, và ecosystem phong phú.
- **Vite**: Build tool hiện đại, nhanh hơn Webpack đáng kể, HMR (Hot Module Replacement) tốt, và hỗ trợ ES modules.
- **React Router v6**: Client-side routing, hỗ trợ nested routes và code splitting.

**State Management và Data Fetching:**
- **React Query (@tanstack/react-query)**: Server state management, tự động caching và refetching, và optimistic updates.
- **Context API**: Client-side state management cho global state như user authentication, theme.

**UI Components và Styling:**
- **Material-UI (MUI)**: Component library với design system nhất quán, responsive design, và accessibility support.
- **Chart.js với react-chartjs-2**: Visualization library cho charts và graphs, dễ sử dụng và customizable.

**Utilities:**
- **Axios**: HTTP client với interceptors, request/response transformation, và error handling.
- **PapaParse**: CSV parsing và generation cho export functionality.

**3.5.4. AI/ML Technologies**

**NLP Models và Libraries:**
- **Transformers (Hugging Face)**: Library cho pre-trained models, hỗ trợ PhoBERT và các models khác.
- **PyTorch**: Deep learning framework, được sử dụng cho training và inference của PhoBERT và BiLSTM models.
- **scikit-learn**: Machine learning library cho traditional ML models (TF-IDF, Logistic Regression).

**Advanced NLP:**
- **sentence-transformers**: Sentence embeddings cho semantic search và similarity.
- **KeyBERT**: Keyword extraction dựa trên BERT embeddings.
- **BERTopic**: Topic modeling với BERT embeddings, cho kết quả tốt hơn LDA.

**3.5.5. Infrastructure và DevOps**

**Containerization:**
- **Docker**: Containerization platform, đảm bảo consistency giữa các môi trường.
- **Docker Compose**: Orchestration tool cho local development và testing.

**Web Server và Reverse Proxy:**
- **Nginx**: Reverse proxy và static file server cho production, load balancing, và SSL termination.
- **Gunicorn + Uvicorn**: ASGI server cho FastAPI trong production.

**Monitoring và Logging:**
- **Prometheus**: Metrics collection và monitoring.
- **Structured Logging**: JSON logging với correlation IDs cho production debugging.

**3.5.6. So sánh và Lý do Lựa chọn**

**Backend Framework:**
- **FastAPI vs Flask**: FastAPI được chọn vì performance tốt hơn (async support), tự động API documentation, và type safety với Pydantic.
- **FastAPI vs Django**: FastAPI được chọn vì nhẹ hơn, phù hợp cho API-first architecture, và không cần các tính năng full-stack của Django.

**Database:**
- **PostgreSQL vs MySQL**: PostgreSQL được chọn vì JSONB support tốt hơn, full-text search mạnh hơn, và phù hợp cho complex queries.
- **PostgreSQL vs MongoDB**: PostgreSQL được chọn vì ACID compliance quan trọng cho transactional data, và relational model phù hợp với use case.

**Frontend Framework:**
- **React vs Vue**: React được chọn vì ecosystem lớn hơn, nhiều thư viện hỗ trợ, và phù hợp cho team có kinh nghiệm với React.
- **React vs Angular**: React được chọn vì learning curve thấp hơn, flexible hơn, và phù hợp cho SPA.

**AI/ML:**
- **PhoBERT vs mBERT**: PhoBERT được chọn vì được pre-train đặc biệt cho tiếng Việt, cho kết quả tốt hơn cho Vietnamese text.
- **PyTorch vs TensorFlow**: PyTorch được chọn vì dynamic computation graph dễ debug, Pythonic API, và phù hợp cho research và development."""
    
    add_paragraph(document, content_3_5_tech)
    
    # Gợi ý chèn ảnh
    add_heading(document, "3.6. Gợi ý chèn hình ảnh và sơ đồ", level=2)
    
    content_3_6 = """**Các vị trí cần chèn hình ảnh:**

1. **Sau phần 3.2.2 (Mô hình dữ liệu)**: 
   - [HÌNH 3.1] Sơ đồ ERD đầy đủ với tất cả các bảng và relationships
   - [HÌNH 3.2] Database schema diagram từ PostgreSQL pgAdmin hoặc DBeaver

2. **Sau phần 3.3.1 (Kiến trúc Backend)**:
   - [HÌNH 3.3] Sơ đồ kiến trúc tổng thể backend (layers, components, data flow)
   - [HÌNH 3.4] Sequence diagram cho một API request hoàn chỉnh (từ client → API → DB → response)

3. **Sau phần 3.3.3 (API Endpoints)**:
   - [HÌNH 3.5] Swagger/OpenAPI documentation screenshot
   - [HÌNH 3.6] Postman collection hoặc API testing results

4. **Sau phần 3.3.5 (Background Jobs)**:
   - [HÌNH 3.7] Redis queue monitoring dashboard
   - [HÌNH 3.8] Job execution timeline diagram"""
    
    add_paragraph(document, content_3_6)
    
    add_page_break(document)

