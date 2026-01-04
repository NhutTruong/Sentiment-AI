Backend package

This folder contains the FastAPI backend and supporting modules.

Key files:
- `app_api.py` - API server (entrypoint: `python -m backend.app_api`)
- `ai_utils.py` - AI helper functions
- `db.py`, `models.py`, `schemas.py` - database models and schema
- `model_utils.py` - helper to validate model artifacts in AI_models/outputs
- `chatbot_service.py` - Chatbot service with multiple AI providers support
- `redis_service.py` - Redis connection management
- `cache_service.py` - Redis-based caching service

## Quick Start

Run locally (from project root):

```bash
python -m backend.app_api
```

## Chatbot Setup (ChatGPT-like experience)

**🚀 Quick Start (5 minutes)**: See `QUICK_START_CHATBOT.md`

**📖 Full Guide**: See `CHATBOT_SETUP.md` for detailed instructions

**🧪 Test Chatbot**: 
```bash
python backend/test_chatbot.py
```

To enable ChatGPT-like chatbot:
1. Get OpenAI API key from https://platform.openai.com/api-keys
2. Add to `.env`: `OPENAI_API_KEY=sk-proj-your-key-here`
3. Install: `pip install openai`
4. Restart server

## Redis Setup

Redis is used for caching, rate limiting, and background jobs.

Default: `redis://localhost:6379/0`

Configure in `.env`:
```bash
REDIS_URL=redis://localhost:6379/0
```

## Documentation

- `CHATBOT_SETUP.md` - Complete chatbot configuration guide
- `QUICK_START_CHATBOT.md` - Quick 5-minute setup guide
- `SETUP_ENV.md` - Environment variables documentation

When deployed with Docker Compose the backend is started with the `backend` service and expects model artifacts under `AI_models/outputs`.
