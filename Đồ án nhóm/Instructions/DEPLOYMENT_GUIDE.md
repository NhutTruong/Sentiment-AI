# 🚀 Sentiview AI - Deployment Guide

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Production Deployment](#production-deployment)
5. [Environment Configuration](#environment-configuration)
6. [Database Setup](#database-setup)
7. [Monitoring & Logging](#monitoring--logging)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements
- **Python**: 3.9+
- **Node.js**: 18+
- **PostgreSQL**: 13+ (or SQLite for development)
- **Redis**: 6+ (for background jobs)
- **Docker & Docker Compose** (optional, for containerized deployment)

### Required Accounts
- Hugging Face account (for model downloads)
- Facebook Developer account (for Facebook crawler)
- Email account (for report sending)

## Local Development

### 1. Clone Repository
```bash
git clone <repository-url>
cd Sentiment
```

### 2. Backend Setup

#### Create Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

#### Install Dependencies
```bash
pip install -r "Đồ án nhóm/requirements.txt"
```

#### Configure Environment
```bash
cd "Đồ án nhóm"
cp .env.example .env
# Edit .env with your configuration
```

#### Initialize Database
```bash
# Run migrations
alembic upgrade head

# Or initialize manually
python -m backend.init_db
```

#### Run Backend
```bash
python -m backend.app_api
# Or
uvicorn backend.app_api:app --reload --host 0.0.0.0 --port 8000
```

### 3. Frontend Setup

```bash
cd "Đồ án nhóm/frontend"
npm install
npm run dev
```

Frontend will be available at `http://localhost:5173`

### 4. Redis (for background jobs)

```bash
# Using Docker
docker run -d -p 6379:6379 redis:7-alpine

# Or install locally
# Ubuntu/Debian: sudo apt-get install redis-server
# macOS: brew install redis
```

## Docker Deployment

### Quick Start

```bash
cd "Đồ án nhóm/Deployment"
docker-compose up --build -d
```

This will start:
- Backend API: `http://localhost:8000`
- Frontend: `http://localhost:3000`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

### Custom Configuration

1. Create `.env` file in `Deployment/` directory
2. Update `docker-compose.yml` if needed
3. Build and run:
```bash
docker-compose -f docker-compose.yml up --build -d
```

### View Logs
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Stop Services
```bash
docker-compose down
```

## Production Deployment

### Option 1: Traditional Server

#### 1. Server Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3.9 python3-pip postgresql redis-server nginx
```

#### 2. Application Setup
```bash
# Clone repository
git clone <repository-url> /opt/sentiview
cd /opt/sentiview

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r "Đồ án nhóm/requirements.txt"
```

#### 3. Database Setup
```bash
# Create PostgreSQL database
sudo -u postgres psql
CREATE DATABASE sentiview;
CREATE USER sentiview_user WITH PASSWORD 'secure-password';
GRANT ALL PRIVILEGES ON DATABASE sentiview TO sentiview_user;
\q

# Run migrations
cd "Đồ án nhóm"
alembic upgrade head
```

#### 4. Configure Environment
```bash
cp .env.example .env
nano .env  # Edit with production values
```

#### 5. Run with Gunicorn
```bash
pip install gunicorn
gunicorn backend.app_api:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000 \
    --access-logfile - \
    --error-logfile -
```

#### 6. Nginx Configuration
```nginx
server {
    listen 80;
    server_name api.sentiview.ai;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}

server {
    listen 80;
    server_name sentiview.ai;

    root /opt/sentiview/Đồ án nhóm/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

#### 7. Systemd Service
Create `/etc/systemd/system/sentiview.service`:
```ini
[Unit]
Description=Sentiview AI Backend
After=network.target

[Service]
User=www-data
WorkingDirectory=/opt/sentiview/Đồ án nhóm
Environment="PATH=/opt/sentiview/.venv/bin"
ExecStart=/opt/sentiview/.venv/bin/gunicorn backend.app_api:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 127.0.0.1:8000

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable sentiview
sudo systemctl start sentiview
```

### Option 2: Cloud Platforms

#### Render.com
1. Connect GitHub repository
2. Set build command: `pip install -r "Đồ án nhóm/requirements.txt"`
3. Set start command: `cd "Đồ án nhóm" && gunicorn backend.app_api:app --workers 4 --worker-class uvicorn.workers.UvicornWorker`
4. Add environment variables
5. Deploy

#### Heroku
```bash
heroku create sentiview-api
heroku addons:create heroku-postgresql
heroku addons:create heroku-redis
heroku config:set DATABASE_URL=...
git push heroku main
```

#### AWS EC2 + ECS
- Use provided Dockerfiles
- Push to ECR
- Deploy via ECS with Fargate

## Environment Configuration

### Required Variables
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string (optional but recommended)

### Optional Variables
- `API_KEY`: API authentication key
- `EMAIL_SENDER`, `EMAIL_PASSWORD`: Email configuration
- `DEVICE`: `cpu` or `cuda`
- `FACEBOOK_ACCESS_TOKEN`: For Facebook crawler
- `SENTRY_DSN`: Error tracking

See `.env.example` for complete list.

## Database Setup

### Initialization
```bash
cd "Đồ án nhóm"
alembic upgrade head
```

### Create Admin User
Set in `.env`:
```
ADMIN_EMAIL=admin@sentiview.ai
ADMIN_PASSWORD=secure-password
```

Or create manually:
```python
from backend.db import SessionLocal
from backend.models import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"])
db = SessionLocal()
admin = User(
    email="admin@sentiview.ai",
    hashed_password=pwd_context.hash("password"),
    is_admin=True
)
db.add(admin)
db.commit()
```

## Monitoring & Logging

### Prometheus Metrics
Access metrics at `/metrics` endpoint.

### Sentry Integration
Set `SENTRY_DSN` in environment variables.

### Logging
Logs are written to stdout. For production, configure log rotation:
```bash
# Use systemd journal
journalctl -u sentiview -f

# Or configure logrotate
```

## Troubleshooting

### Backend won't start
- Check database connection
- Verify environment variables
- Check port availability: `netstat -tulpn | grep 8000`

### Models not loading
- Verify model files in `AI_models/outputs/`
- Check file permissions
- Review logs for specific errors

### Frontend build fails
- Clear node_modules: `rm -rf node_modules && npm install`
- Check Node.js version: `node --version` (should be 18+)

### Database connection errors
- Verify DATABASE_URL format
- Check PostgreSQL is running: `sudo systemctl status postgresql`
- Test connection: `psql $DATABASE_URL`

### Redis connection errors
- Verify Redis is running: `redis-cli ping`
- Check REDIS_URL format
- Background jobs will fail without Redis

## Security Checklist

- [ ] Change default admin password
- [ ] Set strong API_KEY
- [ ] Enable HTTPS (use Let's Encrypt)
- [ ] Configure CORS properly
- [ ] Set up firewall rules
- [ ] Enable database backups
- [ ] Configure rate limiting
- [ ] Set up monitoring alerts
- [ ] Review and update dependencies regularly

## Performance Optimization

- Use connection pooling for database
- Enable Redis caching
- Use CDN for frontend assets
- Configure gzip compression
- Set up load balancing for high traffic
- Use GPU for AI models if available

## Backup & Recovery

### Database Backup
```bash
pg_dump $DATABASE_URL > backup.sql
```

### Restore
```bash
psql $DATABASE_URL < backup.sql
```

### Automated Backups
Set up cron job:
```bash
0 2 * * * pg_dump $DATABASE_URL > /backups/sentiview-$(date +\%Y\%m\%d).sql
```

