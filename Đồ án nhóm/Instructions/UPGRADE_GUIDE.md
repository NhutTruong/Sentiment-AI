# 📖 Hướng Dẫn Sử Dụng Các Tính Năng Nâng Cấp

## 🚀 Quick Start

### 1. Cài Đặt Dependencies Mới

```bash
cd "Đồ án nhóm"
pip install -r requirements.txt
pip install -r requirements-dev.txt  # For development
```

### 2. Cấu Hình Environment Variables

Thêm vào file `.env`:

```bash
# Logging
USE_JSON_LOGGING=false  # true for production (JSON format)
LOG_LEVEL=INFO
LOG_FILE=logs/app.log  # Optional

# Health Checks
HEALTH_CHECK_INTERVAL=30

# Model Registry
MODEL_REGISTRY_FILE=AI_models/model_registry.json
```

### 3. Chạy Backend với Tính Năng Mới

```bash
python -m backend.app_api
```

Backend sẽ tự động:
- ✅ Setup structured logging
- ✅ Register error handlers
- ✅ Add health check endpoints
- ✅ Enable correlation ID tracking
- ✅ Add security headers

## 📊 Health Checks

### Kiểm Tra Health

```bash
# Basic health
curl http://localhost:8000/health/

# Liveness probe (Kubernetes)
curl http://localhost:8000/health/live

# Readiness probe (Kubernetes)
curl http://localhost:8000/health/ready

# Detailed health với system info
curl http://localhost:8000/health/detailed
```

### Response Example

```json
{
  "status": "ready",
  "checks": {
    "database": {
      "status": "ok",
      "message": null,
      "response_time_ms": 2.5
    },
    "redis": {
      "status": "ok",
      "message": null
    }
  },
  "system": {
    "cpu_percent": 15.2,
    "memory": {
      "total_gb": 16.0,
      "available_gb": 8.5,
      "used_percent": 46.9
    }
  }
}
```

## 🔍 Logging

### Structured Logging

Logs sẽ tự động bao gồm:
- Correlation ID
- Timestamp
- Log level
- Module/function name
- Extra context

### Sử Dụng Logger

```python
from backend.logging_config import get_logger

logger = get_logger("my_module")

# Basic logging
logger.info("Processing request")
logger.error("Error occurred", exc_info=exception)

# With context
logger.info(
    "User action",
    user_id=123,
    action="login",
    ip_address="192.168.1.1"
)
```

### JSON Logging (Production)

Set `USE_JSON_LOGGING=true` để enable JSON format:

```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "INFO",
  "logger": "sentiview_api",
  "message": "Request processed",
  "correlation_id": "abc-123-def",
  "module": "app_api",
  "function": "process_request",
  "line": 42
}
```

## ⚠️ Error Handling

### Sử Dụng Custom Exceptions

```python
from backend.exceptions import NotFoundError, ValidationError

# Not found
raise NotFoundError(resource="Product", extra={"product_id": 123})

# Validation error
raise ValidationError(
    detail="Invalid input",
    field="email",
    extra={"value": "invalid-email"}
)
```

### Error Response Format

Tất cả errors sẽ có format nhất quán:

```json
{
  "error": "Resource not found",
  "error_code": "NOT_FOUND",
  "error_type": "NotFoundError",
  "correlation_id": "abc-123-def",
  "resource": "Product"
}
```

## 🧪 Testing

### Chạy Tests

```bash
# All tests
pytest tests/ -v

# With coverage
pytest tests/ -v --cov=backend --cov-report=html

# Specific test
pytest tests/test_health.py -v

# With markers
pytest tests/ -m unit -v
```

### Test Fixtures

```python
from backend.test_utils import client, test_user, test_admin

def test_endpoint(client, test_user):
    response = client.get("/api/endpoint")
    assert response.status_code == 200
```

## 🤖 Model Versioning

### Register Model

```python
from backend.model_versioning import (
    ModelRegistry,
    ModelVersion,
    ModelType
)

registry = ModelRegistry()

model = ModelVersion(
    name="phobert",
    version="1.0.0",
    model_type=ModelType.SENTIMENT,
    path="AI_models/outputs/best_phobert.pt",
    accuracy=0.925,
    f1_score=0.925,
    is_default=True
)

registry.register_model(model)
```

### Get Model

```python
# Get default model
model = registry.get_model(ModelType.SENTIMENT)

# Get specific version
model = registry.get_model(
    ModelType.SENTIMENT,
    name="phobert",
    version="1.0.0"
)
```

### Monitor Performance

```python
from backend.model_versioning import performance_monitor

# Record prediction
performance_monitor.record_prediction(
    model_name="phobert",
    model_version="1.0.0",
    prediction_time_ms=150.5,
    input_length=100,
    success=True
)

# Get stats
stats = performance_monitor.get_stats("phobert", "1.0.0")
print(stats)
# {
#   "total_predictions": 1000,
#   "success_rate": 0.99,
#   "avg_prediction_time_ms": 145.2,
#   "p95_prediction_time_ms": 200.5
# }
```

## 🗄️ Database Indexes

### Tạo Indexes

```python
from backend.db_indexes import create_indexes

create_indexes()
```

Indexes sẽ được tạo tự động cho:
- User table (email, is_admin, created_at)
- Complaint table (user_id, created_at)
- AnalysisResult table (complaint_id, sentiment_label, created_at)

## 🐳 Docker

### Chạy với Docker Compose

```bash
cd Deployment
docker-compose up -d
```

Services:
- Backend: http://localhost:8000
- Frontend: http://localhost:3000
- Prometheus: http://localhost:9090 (optional)
- Grafana: http://localhost:3001 (optional)

### Health Checks

Docker Compose tự động check health:
- Backend: `/health/live`
- PostgreSQL: `pg_isready`
- Redis: `redis-cli ping`

## 🔄 CI/CD

### GitHub Actions

Pipeline tự động chạy khi:
- Push to main/develop
- Pull request

Workflows:
1. **Lint** - Code formatting và linting
2. **Test Backend** - Run tests với coverage
3. **Test Frontend** - Build verification
4. **Security Scan** - Dependency scanning
5. **Docker Build** - Build test

### Local CI Check

```bash
# Run linting
black --check backend/
flake8 backend/

# Run tests
pytest tests/ -v --cov=backend
```

## 📈 Monitoring

### Prometheus Metrics

Metrics endpoint: `http://localhost:8000/metrics`

Metrics:
- `api_requests_total` - Request count
- `request_latency_seconds` - Request latency

### Grafana Dashboards

Nếu enable Grafana:
1. Access: http://localhost:3001
2. Login: admin/admin
3. Import dashboards từ `Deployment/grafana/dashboards/`

## 🔒 Security

### Security Headers

Tự động thêm vào mọi response:
- X-Content-Type-Options: nosniff
- X-Frame-Options: DENY
- X-XSS-Protection: 1; mode=block
- Strict-Transport-Security
- Referrer-Policy

### Correlation IDs

Mọi request sẽ có correlation ID:
- Header: `X-Correlation-ID`
- Response header: `X-Correlation-ID`
- Logs: Tự động include trong logs

## 📝 Best Practices

### 1. Logging
- ✅ Use structured logging với context
- ✅ Include correlation IDs
- ✅ Log errors với exc_info
- ✅ Use appropriate log levels

### 2. Error Handling
- ✅ Use custom exceptions
- ✅ Include correlation IDs
- ✅ Don't expose internal details
- ✅ Provide helpful error messages

### 3. Testing
- ✅ Write unit tests cho mọi function
- ✅ Integration tests cho APIs
- ✅ Test error cases
- ✅ Maintain >80% coverage

### 4. Performance
- ✅ Monitor model performance
- ✅ Use database indexes
- ✅ Cache frequently accessed data
- ✅ Track metrics

## 🆘 Troubleshooting

### Logs không hiển thị correlation ID

Kiểm tra middleware đã được add:
```python
app.add_middleware(CorrelationIDMiddleware)
```

### Health check fails

Kiểm tra:
1. Database connection
2. Redis connection (nếu dùng)
3. System resources

### Tests fail

Kiểm tra:
1. Test database setup
2. Dependencies installed
3. Environment variables

## 📚 Tài Liệu Tham Khảo

- **Professional Upgrades:** `PROFESSIONAL_UPGRADES.md`
- **API Documentation:** `API_DOCUMENTATION.md`
- **Architecture:** `ARCHITECTURE.md`
- **Deployment:** `DEPLOYMENT_GUIDE.md`

---

**Chúc bạn sử dụng thành công!** 🎉

