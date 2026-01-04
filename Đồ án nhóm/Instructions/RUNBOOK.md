Runbook — Deploying Complaint Detection (CPU)

Prerequisites
- Server with Python 3.11+, Docker (optional), and enough disk for model caches.
- Place model artifacts in `outputs/` as described in `MODEL_GUIDE.md`.

Environment
- Create `.env` file with required vars:
  - EMAIL_SENDER, EMAIL_PASSWORD
  - DEVICE=cpu
  - API_KEY (optional)

Run locally (backend only)
1. Create and activate venv
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r "?? án nhóm/requirements.txt"
   ```
2. Start backend API
   ```bash
   python "?? án nhóm/app_api.py"
   ```
3. Start frontend (dev)
   ```bash
   cd "?? án nhóm/frontend"
   npm install
   npm run dev
   ```

Run with Docker Compose (production-like)
1. Build and start services
   ```bash
   docker-compose -f "?? án nhóm/docker-compose.yml" up --build -d
   ```
2. Backend available at http://<host>:8000, frontend at http://<host>:3000

Notes
- For CPU-only deployment keep `DEVICE=cpu`. Transformer-heavy endpoints may still be slow on CPU; prefer the lightweight sklearn path for sentiment in production.
- Configure `HF_HOME` to set Hugging Face cache location if needed.

Troubleshooting
- If frontend cannot reach backend, ensure CORS/proxy settings or use nginx reverse proxy to route `/api` to backend.

