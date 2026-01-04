# Changelog

All notable changes to Sentiview AI will be documented in this file.

## [2.0.0] - 2024-01-15 - Professional Upgrade

### 🚀 Major Features Added

#### Observability & Monitoring
- ✅ Structured logging with JSON format for production
- ✅ Correlation ID tracking across all requests
- ✅ Health check endpoints (`/health/`, `/health/live`, `/health/ready`, `/health/detailed`)
- ✅ System resource monitoring (CPU, memory, disk)
- ✅ Prometheus metrics integration
- ✅ Request/response logging middleware

#### Error Handling
- ✅ Centralized error handling with custom exception classes
- ✅ Consistent error response format
- ✅ Error correlation with request IDs
- ✅ Detailed error logging
- ✅ Error recovery mechanisms

#### Security
- ✅ Security headers middleware (XSS, clickjacking protection)
- ✅ Enhanced input validation
- ✅ Correlation ID tracking for audit
- ✅ Error response sanitization

#### Testing & CI/CD
- ✅ Comprehensive test infrastructure with fixtures
- ✅ Unit and integration tests
- ✅ Test coverage reporting
- ✅ GitHub Actions CI/CD pipeline
- ✅ Automated linting and security scanning
- ✅ Docker build verification

#### Model Management
- ✅ Model versioning and registry
- ✅ Model performance monitoring
- ✅ Prediction metrics tracking (latency, success rate)
- ✅ A/B testing support
- ✅ Model selection (default, active, latest)

#### API Improvements
- ✅ API versioning support
- ✅ Versioned router class
- ✅ Backward compatibility support

#### Database Optimization
- ✅ Database indexes for performance
- ✅ Composite indexes for common queries
- ✅ Full-text search indexes (PostgreSQL)

#### Infrastructure
- ✅ Enhanced Docker Compose with health checks
- ✅ Service dependencies with health conditions
- ✅ Optional Prometheus & Grafana services
- ✅ Network isolation
- ✅ Volume management

### 📝 Documentation
- ✅ `PROFESSIONAL_UPGRADES.md` - Complete upgrade documentation
- ✅ `UPGRADE_GUIDE.md` - Usage guide for new features
- ✅ Updated README with new features
- ✅ Test documentation

### 🔧 Configuration
- ✅ New environment variables for logging
- ✅ Health check configuration
- ✅ Model registry configuration

### 📦 Dependencies
- ✅ Added `psutil` for system monitoring
- ✅ Added `pytest`, `pytest-cov` for testing
- ✅ Added development dependencies in `requirements-dev.txt`

### 🐛 Bug Fixes
- ✅ Improved error handling in middleware
- ✅ Fixed logging configuration issues
- ✅ Enhanced database connection handling

### ⚡ Performance
- ✅ Database query optimization with indexes
- ✅ Improved connection pooling
- ✅ Model performance tracking

---

## [1.0.0] - 2024-01-01 - Initial Release

### Features
- Multi-model sentiment analysis (PhoBERT, BiLSTM, TF-IDF)
- Advanced text processing
- RAG-powered chatbot
- Multi-platform crawlers
- Real-time dashboard
- Product recommendation engine
- Shop analytics
- Alert system
- Batch processing
- Export services

---

## Upgrade Notes

### From 1.0.0 to 2.0.0

1. **Install new dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

2. **Update environment variables:**
   Add to `.env`:
   ```
   USE_JSON_LOGGING=false
   LOG_LEVEL=INFO
   ```

3. **Database indexes:**
   Run once to create indexes:
   ```python
   from backend.db_indexes import create_indexes
   create_indexes()
   ```

4. **Health checks:**
   New endpoints available:
   - `/health/` - Basic health
   - `/health/live` - Liveness probe
   - `/health/ready` - Readiness probe
   - `/health/detailed` - Detailed health

5. **Logging:**
   Logging is now structured. Correlation IDs are automatically added.

6. **Error handling:**
   All errors now return consistent format with correlation IDs.

See `UPGRADE_GUIDE.md` for detailed migration instructions.

