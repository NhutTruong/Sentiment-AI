# 🏗️ Kiến Trúc Hệ Thống Sentiview AI

## 📐 Tổng Quan Kiến Trúc

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Web App    │  │  Mobile App  │  │  API Clients │         │
│  │   (React)    │  │   (Future)   │  │   (Future)   │         │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘         │
└─────────┼──────────────────┼──────────────────┼─────────────────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             │
                    ┌────────▼────────┐
                    │   API Gateway   │
                    │   (FastAPI)     │
                    └────────┬────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
┌───────▼────────┐  ┌────────▼────────┐  ┌───────▼────────┐
│  API Layer     │  │  Auth Layer     │  │  Rate Limiter  │
│  (Endpoints)   │  │  (JWT/API Key)  │  │  (Redis)       │
└───────┬────────┘  └─────────────────┘  └────────────────┘
        │
        │
┌───────▼──────────────────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ AI Services  │  │  Crawlers    │  │  RAG Service │  │
│  │              │  │              │  │              │  │
│  │ - Sentiment  │  │ - Facebook   │  │ - Indexing   │  │
│  │ - Topics     │  │ - Shopee     │  │ - Search     │  │
│  │ - Keywords   │  │ - TikTok     │  │ - Generation │  │
│  │ - Summary    │  │              │  │              │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└───────┬──────────────────────────────────────────────────┘
        │
        │
┌───────▼──────────────────────────────────────────────────┐
│                      DATA LAYER                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  PostgreSQL  │  │    Redis     │  │  File System │  │
│  │              │  │              │  │              │  │
│  │ - Users      │  │ - Cache      │  │ - Models     │  │
│  │ - Complaints │  │ - Queue      │  │ - Indexes    │  │
│  │ - Analysis   │  │ - Sessions   │  │ - Logs       │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└──────────────────────────────────────────────────────────┘
```

## 🔄 Luồng Xử Lý

### 1. Sentiment Analysis Flow

```
User Input
    │
    ▼
Frontend (React)
    │
    ▼
API Gateway (FastAPI)
    │
    ├─► Authentication
    ├─► Rate Limiting
    │
    ▼
Sentiment Service
    │
    ├─► Model Selection (PhoBERT/BiLSTM/TF-IDF)
    ├─► Text Preprocessing
    ├─► Model Inference
    │
    ▼
Response
    │
    ▼
Frontend Display
```

### 2. Crawler Flow

```
Admin Request
    │
    ▼
API Gateway
    │
    ├─► Admin Authentication
    │
    ▼
Crawler Service
    │
    ├─► Platform Selection
    ├─► API/Scraping
    │
    ▼
Background Queue (Redis)
    │
    ▼
Worker Process
    │
    ├─► Data Collection
    ├─► Store to DB
    ├─► Auto Analysis
    │
    ▼
Database (PostgreSQL)
```

### 3. RAG Chatbot Flow

```
User Query
    │
    ▼
Chatbot Interface
    │
    ▼
RAG Service
    │
    ├─► Query Embedding
    ├─► Vector Search (FAISS)
    ├─► Context Retrieval
    ├─► Response Generation
    │
    ▼
Formatted Response
    │
    ▼
User Display
```

## 🗄️ Database Schema

```
┌─────────────┐
│    Users    │
│─────────────│
│ id (PK)     │
│ email       │
│ password    │
│ is_admin    │
│ created_at  │
└──────┬──────┘
       │
       │ 1:N
       │
┌──────▼──────────┐
│   Complaints    │
│─────────────────│
│ id (PK)         │
│ user_id (FK)    │
│ text            │
│ processed_text  │
│ created_at      │
└──────┬──────────┘
       │
       │ 1:1
       │
┌──────▼──────────────┐
│  Analysis Results   │
│─────────────────────│
│ id (PK)             │
│ complaint_id (FK)   │
│ sentiment_label     │
│ sentiment_score     │
│ summary             │
│ keywords            │
│ urgency_score       │
│ urgency_routing     │
│ created_at          │
└─────────────────────┘
```

## 🔐 Security Architecture

```
┌─────────────────────────────────────────┐
│         Security Layers                 │
├─────────────────────────────────────────┤
│                                         │
│  1. API Key Authentication              │
│     - Header: x-api-key                 │
│     - Rate limiting per key             │
│                                         │
│  2. JWT Authentication (Admin)          │
│     - Token-based                       │
│     - Role-based access                 │
│                                         │
│  3. Input Validation                    │
│     - Pydantic schemas                  │
│     - SQL injection protection          │
│                                         │
│  4. Rate Limiting                       │
│     - Redis-backed                      │
│     - Per IP/API key                    │
│                                         │
│  5. CORS Configuration                  │
│     - Whitelist origins                 │
│     - Credentials support               │
│                                         │
└─────────────────────────────────────────┘
```

## 🚀 Deployment Architecture

### Development
```
┌─────────────┐
│  Developer  │
└──────┬──────┘
       │
       ▼
┌─────────────┐     ┌─────────────┐
│   Frontend  │────▶│   Backend   │
│  (Vite Dev) │     │  (Uvicorn)  │
└─────────────┘     └──────┬──────┘
                           │
                  ┌────────┴────────┐
                  │                 │
            ┌─────▼─────┐    ┌─────▼─────┐
            │ SQLite    │    │   Redis   │
            │ (Local)   │    │ (Optional)│
            └───────────┘    └───────────┘
```

### Production (Docker)
```
┌─────────────────────────────────────────┐
│         Docker Compose                  │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────┐  ┌──────────────┐   │
│  │   Frontend   │  │   Backend    │   │
│  │  (Nginx)     │  │  (Gunicorn)  │   │
│  │  Port: 3000  │  │  Port: 8000  │   │
│  └──────────────┘  └──────┬───────┘   │
│                           │            │
│                  ┌────────┴────────┐   │
│                  │                 │   │
│            ┌─────▼─────┐    ┌─────▼─────┐
│            │PostgreSQL │    │   Redis   │
│            │ Port:5432 │    │ Port:6379 │
│            └───────────┘    └───────────┘
│                                         │
└─────────────────────────────────────────┘
```

### Production (Cloud)
```
┌─────────────────────────────────────────┐
│         Load Balancer                   │
└──────────────┬──────────────────────────┘
               │
    ┌──────────┴──────────┐
    │                     │
┌───▼────┐          ┌─────▼────┐
│Frontend│          │ Backend  │
│(CDN)   │          │(Auto-scaled)│
└────────┘          └─────┬────┘
                          │
              ┌───────────┼───────────┐
              │           │           │
        ┌─────▼─────┐ ┌──▼──┐  ┌─────▼─────┐
        │PostgreSQL │ │Redis│  │File Store │
        │(Managed)  │ │Cache│  │(S3/GCS)   │
        └───────────┘ └─────┘  └───────────┘
```

## 📊 Component Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│  │Dashboard │  │ Chatbot  │  │Platforms │            │
│  └──────────┘  └──────────┘  └──────────┘            │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│  │ Predict  │  │ Analysis │  │  Report  │            │
│  └──────────┘  └──────────┘  └──────────┘            │
│                                                         │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/REST
┌────────────────────▼────────────────────────────────────┐
│              Backend (FastAPI)                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────────────────────────────────┐     │
│  │           API Endpoints                      │     │
│  │  /sentiment, /topics, /keywords, /rag/chat  │     │
│  └──────────────────────────────────────────────┘     │
│                                                         │
│  ┌──────────────────────────────────────────────┐     │
│  │           AI Services                        │     │
│  │  - Sentiment Analysis                        │     │
│  │  - Topic Modeling                            │     │
│  │  - Text Processing                           │     │
│  └──────────────────────────────────────────────┘     │
│                                                         │
│  ┌──────────────────────────────────────────────┐     │
│  │           Background Workers                 │     │
│  │  - Crawler Jobs                              │     │
│  │  - Analysis Jobs                             │     │
│  │  - RAG Index Building                        │     │
│  └──────────────────────────────────────────────┘     │
│                                                         │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
   ┌────▼────┐  ┌───▼───┐  ┌────▼────┐
   │PostgreSQL│  │ Redis │  │AI Models│
   └─────────┘  └───────┘  └─────────┘
```

## 🔄 Data Flow Examples

### Example 1: Sentiment Analysis Request

```
1. User enters text in Frontend
   ↓
2. Frontend sends POST /sentiment
   ↓
3. API Gateway validates API key
   ↓
4. Rate limiter checks quota
   ↓
5. Sentiment service:
   - Preprocesses text
   - Loads model (PhoBERT/BiLSTM/TF-IDF)
   - Runs inference
   ↓
6. Returns {label: "POSITIVE", score: 0.95}
   ↓
7. Frontend displays result
```

### Example 2: Crawl Job

```
1. Admin triggers crawl via Frontend
   ↓
2. POST /crawl?platform=facebook&query=...
   ↓
3. Authenticate admin (JWT)
   ↓
4. Enqueue job to Redis Queue
   ↓
5. Return job_id immediately
   ↓
6. Worker picks up job:
   - Calls Facebook API
   - Collects posts/comments
   - Stores to PostgreSQL
   - Triggers auto-analysis
   ↓
7. Analysis results stored
```

## 🎯 Technology Stack

### Frontend
- React 18
- Vite
- Chart.js
- Axios
- React Router

### Backend
- FastAPI
- SQLAlchemy
- Alembic
- Redis Queue
- Prometheus

### AI/ML
- PyTorch
- Transformers (Hugging Face)
- scikit-learn
- sentence-transformers
- KeyBERT, BERTopic

### Infrastructure
- Docker
- Docker Compose
- Nginx
- PostgreSQL
- Redis

## 📈 Scalability Considerations

### Horizontal Scaling
- Stateless API servers
- Load balancer ready
- Database connection pooling
- Redis for shared state

### Vertical Scaling
- GPU support for AI models
- Model caching
- Background job processing

### Performance Optimization
- Model quantization (8-bit)
- Response caching
- Database indexing
- CDN for frontend assets

---

**Kiến trúc này đảm bảo:**
- ✅ Scalability
- ✅ Maintainability
- ✅ Security
- ✅ Performance
- ✅ Reliability

