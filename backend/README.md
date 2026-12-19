# Stitch Vision API

Minimal backend for sending a user-selected Ray-Ban Meta image to OpenAI vision through the Responses API.

## Run locally

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Fill OPENAI_API_KEY, OPENAI_VISION_MODEL and APP_API_TOKEN in .env
set -a && source .env && set +a
uvicorn main:app --reload
```

## Endpoints

- `GET /health` — health check.
- `POST /v1/analyze` — authenticated image analysis.

Example request:

```json
{
  "prompt": "What is this object?",
  "image_base64": "<base64-encoded JPEG bytes>",
  "mime_type": "image/jpeg",
  "session_id": "optional-local-session-id"
}
```

Send the app token as `Authorization: Bearer <APP_API_TOKEN>`.

## Security and limits

- OpenAI API key remains on the server.
- App requests require a separate bearer token.
- Image types are limited to JPEG, PNG and WebP.
- Maximum decoded image size is 8 MB.
- The API does not persist images or prompts.
- Deploy behind HTTPS. Before public release, replace the shared app token with per-user authentication, add rate limiting, request quotas and token rotation.

## Current scope

This service handles still-image analysis. Live mode will call this endpoint only for locally sampled frames at a controlled interval; the iOS client must stop sampling immediately when the user ends the session.
