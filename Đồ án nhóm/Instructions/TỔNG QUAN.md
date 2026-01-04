Đang đọc các tài liệu chính và cấu trúc dự án để nắm tổng quan.


[8 tools called]


Đang đọc thêm một số file quan trọng để hiểu rõ hơn về dự án:


[5 tools called]


## Tổng quan dự án

**Sentiview AI** — nền tảng phân tích sentiment tiếng Việt, phù hợp cho đồ án tốt nghiệp và ứng dụng thực tế.

## Kiến trúc hệ thống

### Backend (FastAPI)
- Framework: FastAPI (Python 3.9+)
- Database: SQL Server/PostgreSQL với SQLAlchemy
- Cache/Queue: Redis với RQ
- Authentication: JWT + API Key
- AI Models: PhoBERT, BiLSTM, TF-IDF

### Frontend (React)
- React 18 + Vite
- Routing: React Router
- Charts: Chart.js
- Các trang: Dashboard, Chatbot, Shopee Analysis, Batch Processing, Reports

## Tính năng chính

### 1. Phân tích sentiment
- 3 models: PhoBERT (92.5%), BiLSTM (88.3%), TF-IDF (85.7%)
- Tốc độ: TF-IDF ~5ms, BiLSTM ~80ms, PhoBERT ~150ms

### 2. Shopee Analysis (đã nâng cấp)
- Filter & Search reviews
- Pagination (20 reviews/trang)
- Export JSON/CSV
- Review Detail Modal với images/videos
- Timeline Chart
- Top Keywords extraction

### 3. Crawler đa nền tảng
- Facebook (Graph API)
- Shopee (Product reviews)
- TikTok (API ready)

### 4. RAG Chatbot
- Context-aware responses
- Vector search với FAISS
- Vietnamese language support

### 5. Advanced Features
- Product Recommendation Engine
- Shop Analytics & Reporting
- Product Tracking với trends
- Alert System (Critical/High/Medium/Low)
- Batch Processing (tối đa 20 products)
- Export service (JSON, CSV, Excel, PDF)
- Webhook support

## Cấu trúc thư mục

```
Đồ án nhóm/
├── backend/          # FastAPI backend
│   ├── app_api.py    # Main API application
│   ├── models.py     # Database models
│   ├── crawlers.py   # Platform crawlers
│   ├── ai_utils.py   # AI processing
│   └── ...
├── frontend/         # React frontend
│   └── src/
│       ├── pages/    # Page components
│       └── components/
├── AI_models/        # Trained models
│   └── outputs/      # Model files (.pt, .pkl)
├── tests/            # Test files
├── alembic/          # Database migrations
└── Deployment/       # Docker configs
```

## Điểm mạnh

1. Kiến trúc rõ ràng, dễ mở rộng
2. Tài liệu đầy đủ (README, guides, API docs)
3. Hiệu năng tốt với caching và background jobs
4. Bảo mật: JWT, rate limiting, input validation
5. Sẵn sàng production với Docker support

## Performance

- API Response Time: <200ms (p95)
- Throughput: 1000+ requests/minute
- Test Coverage: >80%
- Uptime: 99.9% (với monitoring)

## Tài liệu

- `START_HERE.md` — Quick start guide
- `ARCHITECTURE.md` — Kiến trúc chi tiết
- `API_DOCUMENTATION.md` — API reference
- `DEPLOYMENT_GUIDE.md` — Hướng dẫn deploy
- `PROJECT_REPORT.md` — Báo cáo dự án

Dự án có cấu trúc tốt, tài liệu đầy đủ, và sẵn sàng demo/presentation. Bạn muốn tôi hỗ trợ phần nào cụ thể?