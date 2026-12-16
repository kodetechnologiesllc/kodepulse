# KØDE Pulse

Digital business cards + personal agent.

## Run locally
    pip install -r requirements.txt
    uvicorn app.main:app --reload

## Environment variables (set these on Render)
- SECRET_KEY      required. A long random string (signs login cookies).
- DATABASE_URL    required on Render. Use a Render Postgres "Internal Database URL".
- WEBHOOK_SECRET  required for /api/webhook. Your messaging provider sends it in the X-Webhook-Secret header.
- PUBLIC_BASE_URL optional. e.g. https://kodepulse.onrender.com
- OPENAI_API_KEY  optional. Without it the agent gives a simple canned reply.
