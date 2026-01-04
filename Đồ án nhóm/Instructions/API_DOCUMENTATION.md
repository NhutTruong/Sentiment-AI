# 📚 Sentiview AI - API Documentation

## Base URL
```
Production: https://api.sentiview.ai
Development: http://localhost:8000
```

## Authentication

### API Key Authentication
Most endpoints require an API key. Include it in the request header:
```
x-api-key: your-api-key-here
```

### JWT Authentication (Admin)
Admin endpoints require JWT token. Get token via `/auth/login`:
```
Authorization: Bearer <token>
```

## Endpoints

### Health & Status

#### `GET /health`
Check API health status.

**Response:**
```json
{
  "status": "ok"
}
```

#### `GET /status`
Get system status including model availability.

**Response:**
```json
{
  "found": {
    "phobert": true,
    "bilstm": true,
    "sklearn": true
  },
  "missing": [],
  "loaded": {
    "summarizer_loaded": true,
    "sentiment_loaded": false,
    "reply_loaded": true
  }
}
```

### Sentiment Analysis

#### `POST /sentiment`
Analyze sentiment of Vietnamese text.

**Request:**
```json
{
  "text": "Sản phẩm này rất tốt, tôi rất hài lòng",
  "use_lightweight": true
}
```

**Response:**
```json
{
  "label": "POSITIVE",
  "score": 0.95
}
```

### Text Summarization

#### `POST /summarize`
Summarize Vietnamese text.

**Request:**
```json
{
  "text": "Long text here...",
  "max_len": 50
}
```

**Response:**
```json
{
  "summary": "Tóm tắt ngắn gọn..."
}
```

#### `POST /summarize/bartpho`
Summarize using BARTpho model (advanced).

### Keyword Extraction

#### `POST /keywords`
Extract keywords using TF-IDF.

**Request:**
```json
{
  "texts": ["Text 1", "Text 2"],
  "top_n": 10
}
```

**Response:**
```json
{
  "keywords": ["keyword1", "keyword2", ...]
}
```

#### `POST /keywords/keybert`
Extract keywords using KeyBERT (advanced).

### Topic Modeling

#### `POST /topics`
Topic modeling using TF-IDF + KMeans.

**Request:**
```json
{
  "texts": ["Text 1", "Text 2", ...],
  "n_topics": 8,
  "top_n_terms": 8
}
```

**Response:**
```json
{
  "topics": [
    {
      "topic_id": 0,
      "top_terms": ["term1", "term2", ...],
      "size": 10
    }
  ],
  "labels": [0, 1, 0, ...]
}
```

#### `POST /topics/bertopic`
Topic modeling using BERTopic (advanced).

### Advanced Detection

#### `POST /hatespeech`
Detect hate speech in text.

**Request:**
```json
{
  "text": "Text to analyze"
}
```

**Response:**
```json
{
  "is_hatespeech": false,
  "confidence": 0.1,
  "label": "clean",
  "keyword_matches": 0
}
```

#### `POST /sarcasm`
Detect sarcasm in text.

**Request:**
```json
{
  "text": "Text to analyze"
}
```

**Response:**
```json
{
  "is_sarcastic": false,
  "confidence": 0.2,
  "indicators": {
    "has_sarcasm_words": false,
    "excessive_punctuation": false,
    "sentiment_mismatch": false
  }
}
```

### Urgency Scoring

#### `POST /urgency`
Score urgency level of complaint.

**Request:**
```json
{
  "text": "Complaint text"
}
```

**Response:**
```json
{
  "score": 0.75,
  "routing": "escalate",
  "keyword_count": 3,
  "exclaims": 2,
  "negative_flag": 1
}
```

### RAG & Chatbot

#### `POST /rag/index`
Build RAG index from documents (Admin only).

**Request:**
```json
{
  "source": "db",
  "name": "default",
  "enqueue": false
}
```

#### `POST /rag/search`
Search RAG index.

**Request:**
```json
{
  "query": "Search query",
  "top_k": 5,
  "name": "default"
}
```

#### `POST /rag/chat`
Chat with RAG-powered chatbot.

**Request:**
```json
{
  "query": "User question",
  "top_k": 3,
  "max_len": 200,
  "name": "default"
}
```

**Response:**
```json
{
  "answer": "AI response",
  "sources": [
    {
      "id": "doc1",
      "text": "Source text",
      "score": 0.95
    }
  ]
}
```

### Crawlers

#### `POST /crawl`
Enqueue crawl job (Admin only).

**Query Parameters:**
- `platform`: facebook | shopee | tiktok
- `query`: Search query or product ID
- `limit`: Number of items to crawl (default: 100)

**Response:**
```json
{
  "job_id": "job-123",
  "status": "queued",
  "platform": "facebook"
}
```

### Data Management

#### `POST /complaints`
Create a new complaint.

**Request:**
```json
{
  "user_id": 1,
  "text": "Complaint text"
}
```

**Response:**
```json
{
  "complaint_id": 123,
  "analysis_id": 456
}
```

#### `GET /complaints/{complaint_id}`
Get complaint with analysis.

**Response:**
```json
{
  "complaint": {
    "id": 123,
    "text": "Complaint text",
    "created_at": "2024-01-01T00:00:00"
  },
  "analysis": {
    "sentiment_label": "NEGATIVE",
    "sentiment_score": 0.85,
    "summary": "Summary...",
    "keywords": "keyword1, keyword2",
    "urgency_score": 0.75,
    "urgency_routing": "escalate"
  }
}
```

### Authentication

#### `POST /auth/register`
Register new user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "secure-password"
}
```

#### `POST /auth/login`
Login and get JWT token.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "secure-password"
}
```

**Response:**
```json
{
  "access_token": "jwt-token-here",
  "token_type": "bearer"
}
```

### Metrics

#### `GET /metrics`
Prometheus metrics endpoint.

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message"
}
```

**Status Codes:**
- `200`: Success
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `429`: Rate Limit Exceeded
- `500`: Internal Server Error

## Rate Limiting

- Default: 60 requests per minute
- Burst: 120 requests
- Headers included in response:
  - `X-RateLimit-Limit`
  - `X-RateLimit-Remaining`
  - `X-RateLimit-Reset`

## Interactive Documentation

Visit `/docs` for Swagger UI or `/redoc` for ReDoc interface.

