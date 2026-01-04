Deployment assets

- `backend.Dockerfile` — Dockerfile that runs the Python FastAPI backend from `backend/`
- `docker-compose.yml` — Compose file building backend, frontend, Postgres and Redis. It maps `AI_models/outputs` into the backend container at `/app/outputs`.

To run (from project root):

```bash
docker-compose -f Deployment/docker-compose.yml up --build -d
```
