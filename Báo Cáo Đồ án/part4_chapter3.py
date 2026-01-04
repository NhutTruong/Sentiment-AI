"""
Chương 3: Phân tích và thiết kế hệ thống
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from utils import add_heading, add_paragraph, add_page_break

def create_chapter3(document):
    """Tạo Chương 3: Phân tích và thiết kế hệ thống"""
    add_heading(document, "CHƯƠNG 3: PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG", level=1)
    
    # 3.1 Yêu cầu chức năng và phi chức năng
    add_heading(document, "3.1. Yêu cầu chức năng và phi chức năng", level=2)
    
    add_heading(document, "3.1.1. Yêu cầu chức năng", level=3)
    content_3_1_1 = """**FR1 - Quản lý người dùng:**
- Đăng ký, đăng nhập, đăng xuất
- Quản lý thông tin cá nhân
- Xác thực và phân quyền người dùng

**FR2 - Tìm kiếm và so sánh sản phẩm:**
- Tìm kiếm sản phẩm từ Shopee và TikTok Shop
- So sánh sản phẩm giữa các nền tảng
- Lọc và sắp xếp kết quả tìm kiếm
- Xem chi tiết sản phẩm

**FR3 - Theo dõi giá cả:**
- Thêm sản phẩm vào danh sách theo dõi
- Tự động cập nhật giá sản phẩm
- Gửi thông báo khi giá thay đổi hoặc có khuyến mãi
- Xem lịch sử thay đổi giá

**FR4 - Hệ thống gợi ý:**
- Gợi ý sản phẩm dựa trên lịch sử mua sắm
- Gợi ý sản phẩm tương tự
- Gợi ý sản phẩm phổ biến
- Gợi ý sản phẩm khuyến mãi

**FR5 - Quản lý danh sách:**
- Tạo và quản lý danh sách yêu thích
- Lưu lịch sử tìm kiếm
- Lưu lịch sử xem sản phẩm
- Quản lý danh sách theo dõi giá

**FR6 - Phân tích và đánh giá:**
- Xem thống kê về sản phẩm
- Đánh giá độ tin cậy của người bán
- Phân tích xu hướng giá cả
- So sánh đánh giá giữa các nền tảng"""
    add_paragraph(document, content_3_1_1)
    
    add_heading(document, "3.1.2. Yêu cầu phi chức năng", level=3)
    content_3_1_2 = """**NFR1 - Hiệu năng:**
- Thời gian phản hồi API < 2 giây
- Hỗ trợ tối thiểu 1000 người dùng đồng thời
- Tải trang web < 3 giây

**NFR2 - Bảo mật:**
- Mã hóa dữ liệu người dùng
- Xác thực và phân quyền an toàn
- Bảo vệ chống SQL injection, XSS
- Tuân thủ GDPR và các quy định bảo mật

**NFR3 - Khả năng mở rộng:**
- Kiến trúc hỗ trợ mở rộng theo chiều ngang
- Dễ dàng thêm nền tảng mới
- Hỗ trợ tăng số lượng người dùng

**NFR4 - Khả năng sử dụng:**
- Giao diện thân thiện, dễ sử dụng
- Responsive design cho mobile và desktop
- Hỗ trợ đa ngôn ngữ (tiếng Việt, tiếng Anh)

**NFR5 - Độ tin cậy:**
- Uptime > 99%
- Có cơ chế backup và khôi phục dữ liệu
- Xử lý lỗi và exception handling"""
    add_paragraph(document, content_3_1_2)
    
    # 3.2 Use Case Diagram
    add_heading(document, "3.2. Use Case Diagram", level=2)
    
    content_3_2 = """Use Case Diagram mô tả các tương tác giữa người dùng và hệ thống. Các actor chính bao gồm:

- **Người dùng (User)**: Người dùng thông thường sử dụng ứng dụng
- **Hệ thống (System)**: Hệ thống quản lý dữ liệu và xử lý nghiệp vụ
- **Shopee API**: API của nền tảng Shopee
- **TikTok Shop API**: API của nền tảng TikTok Shop

**Các Use Case chính:**
1. Đăng ký/Đăng nhập
2. Tìm kiếm sản phẩm
3. So sánh sản phẩm
4. Theo dõi giá cả
5. Xem gợi ý sản phẩm
6. Quản lý danh sách yêu thích
7. Xem thống kê và phân tích
8. Cập nhật thông tin cá nhân

**Sơ đồ Use Case:**

```
                    ┌──────────────┐
                    │   Người dùng │
                    └──────┬───────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
        ▼                  ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│  Đăng ký/    │   │  Tìm kiếm    │   │  So sánh     │
│  Đăng nhập   │   │  sản phẩm    │   │  sản phẩm    │
└──────────────┘   └──────────────┘   └──────────────┘
        │                  │                  │
        ▼                  ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│  Quản lý     │   │  Theo dõi    │   │  Xem gợi ý   │
│  tài khoản   │   │  giá cả      │   │  sản phẩm    │
└──────────────┘   └──────────────┘   └──────────────┘
        │                  │                  │
        ▼                  ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│  Danh sách   │   │  Thống kê    │   │  Phân tích    │
│  yêu thích   │   │  và báo cáo  │   │  sản phẩm     │
└──────────────┘   └──────────────┘   └──────────────┘
```"""
    add_paragraph(document, content_3_2)
    
    # 3.3 Sơ đồ lớp (Class Diagram)
    add_heading(document, "3.3. Sơ đồ lớp (Class Diagram)", level=2)
    
    content_3_3 = """Sơ đồ lớp mô tả cấu trúc các lớp trong hệ thống và mối quan hệ giữa chúng.

**Các lớp chính:**

1. **User**: Quản lý thông tin người dùng
   - Attributes: id, username, email, password, created_at
   - Methods: register(), login(), updateProfile()

2. **Product**: Quản lý thông tin sản phẩm
   - Attributes: id, name, description, price, platform, seller_id
   - Methods: search(), compare(), getDetails()

3. **PriceTracker**: Theo dõi giá cả
   - Attributes: id, product_id, user_id, target_price, current_price
   - Methods: track(), updatePrice(), notify()

4. **RecommendationEngine**: Hệ thống gợi ý
   - Attributes: user_id, algorithm_type
   - Methods: generateRecommendations(), updateModel()

5. **FavoriteList**: Danh sách yêu thích
   - Attributes: id, user_id, product_id, created_at
   - Methods: add(), remove(), getList()

6. **SearchHistory**: Lịch sử tìm kiếm
   - Attributes: id, user_id, query, results_count, timestamp
   - Methods: save(), getHistory()

**Sơ đồ Class Diagram:**

```
┌─────────────────────────┐
│         User            │
├─────────────────────────┤
│ - id: string            │
│ - username: string      │
│ - email: string         │
│ - password_hash: string │
│ - created_at: Date      │
├─────────────────────────┤
│ + register()            │
│ + login()                │
│ + updateProfile()        │
└───────────┬─────────────┘
            │ 1
            │ *
┌───────────▼─────────────┐
│      PriceTracker       │
├─────────────────────────┤
│ - id: string            │
│ - user_id: FK           │
│ - product_id: FK        │
│ - target_price: float   │
│ - current_price: float  │
│ - is_active: boolean    │
├─────────────────────────┤
│ + track()                │
│ + updatePrice()          │
│ + notify()               │
└───────────┬─────────────┘
            │ *
            │ 1
┌───────────▼─────────────┐
│        Product          │
├─────────────────────────┤
│ - id: string            │
│ - name: string          │
│ - description: string   │
│ - price: float          │
│ - platform: string      │
│ - seller_id: FK         │
│ - image_url: string     │
├─────────────────────────┤
│ + search()              │
│ + compare()             │
│ + getDetails()          │
└─────────────────────────┘
```"""
    add_paragraph(document, content_3_3)
    
    # 3.4 Sơ đồ tuần tự (Sequence Diagram)
    add_heading(document, "3.4. Sơ đồ tuần tự (Sequence Diagram)", level=2)
    
    add_heading(document, "3.4.1. Luồng tìm kiếm sản phẩm", level=3)
    content_3_4_1 = """Luồng tìm kiếm sản phẩm mô tả quá trình người dùng tìm kiếm sản phẩm:

1. Người dùng nhập từ khóa tìm kiếm
2. Frontend gửi request đến Backend API
3. Backend xử lý request và gọi API của Shopee và TikTok Shop
4. Backend nhận dữ liệu từ các nền tảng
5. Backend xử lý và chuẩn hóa dữ liệu
6. Backend trả về kết quả cho Frontend
7. Frontend hiển thị kết quả cho người dùng

**Sơ đồ Sequence Diagram:**

```
Người dùng    Frontend      Backend      Shopee API    TikTok API
    │            │             │              │              │
    │───Search───>│             │              │              │
    │            │───GET /api/products/search─>│              │
    │            │             │              │              │
    │            │             │───API Call───>│              │
    │            │             │              │              │
    │            │             │<──Response────│              │
    │            │             │              │              │
    │            │             │───API Call─────────────────>│
    │            │             │              │              │
    │            │             │<──Response──────────────────│
    │            │             │              │              │
    │            │             │───Process & Normalize Data──│
    │            │             │              │              │
    │            │<──Response───│              │              │
    │            │              │              │              │
    │<──Results──│              │              │              │
```"""
    add_paragraph(document, content_3_4_1)
    
    add_heading(document, "3.4.2. Luồng theo dõi giá cả", level=3)
    content_3_4_2 = """Luồng theo dõi giá cả mô tả quá trình hệ thống tự động cập nhật và thông báo giá:

1. Người dùng thêm sản phẩm vào danh sách theo dõi
2. Hệ thống lưu thông tin theo dõi vào database
3. Background job định kỳ kiểm tra giá sản phẩm
4. Hệ thống so sánh giá hiện tại với giá đã lưu
5. Nếu có thay đổi, hệ thống gửi thông báo cho người dùng
6. Cập nhật giá mới vào database

**Sơ đồ Sequence Diagram:**

```
Người dùng    Frontend      Backend      Background Job   Platform API
    │            │             │              │                │
    │───Add Track─>│             │              │                │
    │            │───POST /api/trackers───>│              │                │
    │            │             │───Save to DB──│                │
    │            │<──Success───│              │                │
    │<──Success──│             │              │                │
    │            │             │              │───Check Price──>│
    │            │             │              │<──Price Data───│
    │            │             │              │───Compare & Update─│
    │            │             │<──Notify if Changed───│                │
    │<──Notification──│             │              │                │
```"""
    add_paragraph(document, content_3_4_2)
    
    # 3.5 Kiến trúc hệ thống
    add_heading(document, "3.5. Kiến trúc hệ thống", level=2)
    
    add_heading(document, "3.5.1. Phân chia Backend và Frontend", level=3)
    content_3_5_1 = """Hệ thống được chia thành hai phần chính:

**Backend:**
- Xây dựng bằng Node.js với Express framework
- Xử lý logic nghiệp vụ
- Kết nối với database (PostgreSQL hoặc MySQL)
- Tích hợp với API của Shopee và TikTok Shop
- Xử lý authentication và authorization
- Background jobs cho việc cập nhật giá và gửi thông báo
- API Gateway để quản lý các endpoint

**Frontend:**
- Xây dựng bằng React với các thư viện hỗ trợ
- Giao diện người dùng responsive
- State management với Redux hoặc Context API
- Routing với React Router
- UI components với Material-UI hoặc Ant Design
- Tích hợp với Backend API qua RESTful API"""
    add_paragraph(document, content_3_5_1)
    
    add_heading(document, "3.5.3. Chi tiết các tầng", level=3)
    content_3_5_2 = """Kiến trúc hệ thống được thiết kế theo mô hình 3 tầng:

**Tầng Presentation (Frontend):**
- React Application
- Responsive Web Design
- Client-side routing và state management

**Tầng Business Logic (Backend):**
- RESTful API Server
- Authentication & Authorization
- Business Logic Processing
- Data Validation
- Recommendation Engine
- Price Tracking Service

**Tầng Data Access:**
- Database (PostgreSQL/MySQL)
- Cache (Redis)
- External APIs (Shopee, TikTok Shop)
- File Storage (cho hình ảnh, logs)

**Các thành phần hỗ trợ:**
- Message Queue (RabbitMQ/Redis) cho background jobs
- Task Scheduler (Cron jobs) cho việc cập nhật giá định kỳ
- Notification Service cho việc gửi thông báo
- Logging và Monitoring System"""
    add_paragraph(document, content_3_5_2)
    
    # 3.6 Mô hình dữ liệu (ERD)
    add_heading(document, "3.6. Mô hình dữ liệu (ERD)", level=2)
    
    content_3_6 = """Mô hình dữ liệu Entity-Relationship Diagram mô tả các thực thể và mối quan hệ trong hệ thống.

**Các thực thể chính:**

1. **Users** (Người dùng)
   - id (PK)
   - username
   - email
   - password_hash
   - created_at
   - updated_at

2. **Products** (Sản phẩm)
   - id (PK)
   - name
   - description
   - price
   - platform (Shopee/TikTok Shop)
   - seller_id
   - product_url
   - image_url
   - created_at
   - updated_at

3. **Sellers** (Người bán)
   - id (PK)
   - name
   - platform
   - rating
   - shop_url
   - created_at

4. **PriceHistory** (Lịch sử giá)
   - id (PK)
   - product_id (FK)
   - price
   - discount
   - recorded_at

5. **PriceTrackers** (Theo dõi giá)
   - id (PK)
   - user_id (FK)
   - product_id (FK)
   - target_price
   - is_active
   - created_at

6. **Favorites** (Yêu thích)
   - id (PK)
   - user_id (FK)
   - product_id (FK)
   - created_at

7. **SearchHistory** (Lịch sử tìm kiếm)
   - id (PK)
   - user_id (FK)
   - query
   - results_count
   - timestamp

8. **Recommendations** (Gợi ý)
   - id (PK)
   - user_id (FK)
   - product_id (FK)
   - score
   - algorithm_type
   - created_at

**Mối quan hệ:**
- User 1:N PriceTracker
- User 1:N Favorites
- User 1:N SearchHistory
- User 1:N Recommendations
- Product 1:N PriceHistory
- Product 1:N PriceTrackers
- Product 1:N Favorites
- Product 1:N Recommendations
- Seller 1:N Products

**Sơ đồ ERD:**

```
┌──────────────┐         ┌──────────────┐         ┌──────────────┐
│    Users     │         │   Products   │         │   Sellers    │
├──────────────┤         ├──────────────┤         ├──────────────┤
│ id (PK)      │         │ id (PK)      │         │ id (PK)      │
│ username     │         │ name         │         │ name         │
│ email        │         │ description  │         │ platform     │
│ password_hash│         │ price        │         │ rating       │
│ created_at   │         │ platform     │         │ shop_url     │
└──────┬───────┘         │ seller_id(FK)├────────>│ created_at   │
       │                 │ image_url    │         └──────────────┘
       │                 │ created_at   │
       │                 └──────┬───────┘
       │                        │
       │                 ┌──────▼───────┐
       │                 │ PriceHistory  │
       │                 ├──────────────┤
       │                 │ id (PK)      │
       │                 │ product_id(FK)│
       │                 │ price        │
       │                 │ discount     │
       │                 │ recorded_at  │
       │                 └──────────────┘
       │
┌──────▼───────┐         ┌──────────────┐
│PriceTrackers │         │  Favorites   │
├──────────────┤         ├──────────────┤
│ id (PK)      │         │ id (PK)      │
│ user_id (FK) │         │ user_id (FK) │
│ product_id(FK)│        │ product_id(FK)│
│ target_price │         │ created_at   │
│ is_active    │         └──────────────┘
│ created_at   │
└──────────────┘
       │
┌──────▼───────┐         ┌──────────────┐
│SearchHistory │         │Recommendations│
├──────────────┤         ├──────────────┤
│ id (PK)      │         │ id (PK)      │
│ user_id (FK) │         │ user_id (FK) │
│ query        │         │ product_id(FK)│
│ results_count│         │ score        │
│ timestamp    │         │ algorithm_type│
└──────────────┘         │ created_at   │
                         └──────────────┘
```"""
    add_paragraph(document, content_3_6)
    
    add_page_break(document)

