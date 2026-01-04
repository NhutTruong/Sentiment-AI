"""
Các sơ đồ dạng text để chèn vào báo cáo
"""

# Use Case Diagram
USE_CASE_DIAGRAM = """
┌─────────────────────────────────────────────────────────────┐
│                    USE CASE DIAGRAM                          │
└─────────────────────────────────────────────────────────────┘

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
"""

# Class Diagram
CLASS_DIAGRAM = """
┌─────────────────────────────────────────────────────────────┐
│                    CLASS DIAGRAM                             │
└─────────────────────────────────────────────────────────────┘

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
            │
            │ 1
            │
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
            │
            │ *
            │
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
└───────────┬─────────────┘
            │
            │ *
            │
            │ 1
┌───────────▼─────────────┐
│      Recommendation     │
│        Engine           │
├─────────────────────────┤
│ - user_id: FK           │
│ - algorithm_type: string│
├─────────────────────────┤
│ + generateRecommendations()│
│ + updateModel()         │
└─────────────────────────┘
"""

# Sequence Diagram - Tìm kiếm sản phẩm
SEQUENCE_SEARCH = """
┌─────────────────────────────────────────────────────────────┐
│     SEQUENCE DIAGRAM - TÌM KIẾM SẢN PHẨM                     │
└─────────────────────────────────────────────────────────────┘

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
    │            │              │              │              │
"""

# Sequence Diagram - Theo dõi giá
SEQUENCE_PRICE_TRACK = """
┌─────────────────────────────────────────────────────────────┐
│     SEQUENCE DIAGRAM - THEO DÕI GIÁ CẢ                      │
└─────────────────────────────────────────────────────────────┘

Người dùng    Frontend      Backend      Background Job   Platform API
    │            │             │              │                │
    │───Add Track─>│             │              │                │
    │            │───POST /api/trackers───>│              │                │
    │            │             │              │                │
    │            │             │───Save to DB──│                │
    │            │             │              │                │
    │            │<──Success───│              │                │
    │<──Success──│             │              │                │
    │            │             │              │                │
    │            │             │              │───Check Price──>│
    │            │             │              │                │
    │            │             │              │<──Price Data───│
    │            │             │              │                │
    │            │             │              │───Compare & Update─│
    │            │             │              │                │
    │            │             │<──Notify if Changed───│                │
    │            │             │              │                │
    │<──Notification──│             │              │                │
    │            │             │              │                │
"""

# ERD Diagram
ERD_DIAGRAM = """
┌─────────────────────────────────────────────────────────────┐
│              ERD - MÔ HÌNH DỮ LIỆU                          │
└─────────────────────────────────────────────────────────────┘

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
"""

# System Architecture
SYSTEM_ARCHITECTURE = """
┌─────────────────────────────────────────────────────────────┐
│              KIẾN TRÚC HỆ THỐNG                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              React Frontend Application               │   │
│  │  - React Router (Routing)                             │   │
│  │  - Redux/Context API (State Management)               │   │
│  │  - Material-UI / Ant Design (UI Components)          │   │
│  │  - Axios (HTTP Client)                                │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP/REST API
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Node.js + Express Backend                │   │
│  │  - RESTful API Server                                 │   │
│  │  - Authentication & Authorization (JWT)               │   │
│  │  - Business Logic Processing                          │   │
│  │  - Recommendation Engine                              │   │
│  │  - Price Tracking Service                             │   │
│  │  - Background Jobs (Bull + Redis)                    │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│  PostgreSQL  │      │    Redis     │      │  External     │
│  Database    │      │    Cache     │      │  APIs         │
│              │      │              │      │  (Shopee/     │
│  - Users     │      │  - Sessions   │      │   TikTok)     │
│  - Products  │      │  - Cache      │      │               │
│  - Trackers  │      │  - Queue      │      │               │
└──────────────┘      └──────────────┘      └──────────────┘
"""

# Sequence Diagram - API Request Flow (tổng quát)
API_REQUEST_FLOW = """
┌─────────────────────────────────────────────────────────────┐
│     SEQUENCE DIAGRAM - API REQUEST FLOW                     │
└─────────────────────────────────────────────────────────────┘

Client       Frontend        Backend        Redis        Database      External APIs
   │            │              │              │             │              │
   │──Request──>│              │              │             │              │
   │            │──HTTP Call──>│              │             │              │
   │            │              │──Check Cache─>│             │              │
   │            │              │              │             │              │
   │            │              │<─Cache Hit?──│             │              │
   │            │              │              │             │              │
   │            │              │──If miss────────────Query───────────────>│
   │            │              │              │             │              │
   │            │              │              │<──────────Results─────────│
   │            │              │              │             │              │
   │            │              │────────────Persist────────>│              │
   │            │              │              │             │              │
   │            │              │────────────Update Cache───>│              │
   │            │              │              │             │              │
   │            │<─────────────Response──────│             │              │
   │<───────────Response───────│              │             │              │
   │            │              │              │             │              │
"""

