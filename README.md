# Django Prompts Service

## Quickstart (local dev)

Prereqs: Python 3.9+, macOS/Linux recommended.

```bash
# Clone this repo (or copy project files here)
cd /path/to/django-prompts
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt

# Migrate
python manage.py makemigrations
python manage.py migrate

# Run dev server with ASGI (Channels)
daphne -b 0.0.0.0 -p 8000 prompts_service.asgi:application
# Or: python manage.py runserver 0.0.0.0:8000  # (HTTP only, websockets require daphne/uvicorn)
```

Open http://localhost:8000/ to use the simple UI.

## API

- **Register**: `POST /api/auth/register` with JSON `{"username":"u","password":"p"}`
- **JWT token**: `POST /api/auth/token/` with same body → `{access, refresh}`
- **Refresh**: `POST /api/auth/token/refresh/`
- **Create prompt**: `POST /api/prompts`
  - Body: `{ "prompt_text": "...", "send_via_ws": true|false, "channel": "demo1" }`
  - Throttling: 1/sec and 10/min per user/IP
- **Similar prompts**: `GET /api/prompts/similar?prompt=...&k=5`
- **Health**: `GET /health/`
- **WebSocket**: `ws://localhost:8000/ws/stream/<channel>/`

## Environment

- copy `env.example` to `.env` and fill in the values
- To enable Google Gemini for real LLM responses:
  - `GOOGLE_API_KEY=...` (required to call Gemini)
  - `GEMINI_MODEL=gemini-2.5-flash` (optional; default shown)
  - If `GOOGLE_API_KEY` is missing or an error occurs, the service falls back to a local placeholder response.

## Database migration

```bash
# create migrations
python manage.py makemigrations
# apply migrations to database
python manage.py migrate
```

## Tests

```bash
. .venv/bin/activate
python manage.py test
```

## Logging & Monitoring

- Logs to console with a simple formatter.
- `GET /health/` returns `{status: ok}`.

## Deployment (AWS plan)

- Containerize with a `Dockerfile` running `daphne prompts_service.asgi:application` and `collectstatic`.
- Use AWS ECS Fargate or Elastic Beanstalk. Attach a load balancer that supports websockets.
- Use AWS RDS Postgres and ElastiCache Redis (for Channels layer in production).
- Set env vars: `SECRET_KEY`, `DEBUG=false`, `ALLOWED_HOSTS`, `DATABASE_URL`, `CHANNEL_LAYER=redis://...`.
- Store static files on S3 (via WhiteNoise or `collectstatic` to S3) if needed.
- Optionally provision with Terraform (VPC, ALB, ECS service, RDS, ElastiCache, SecurityGroups, IAM).
