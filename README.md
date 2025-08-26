# FeedbackReports

Backend: FastAPI + MongoDB; Frontend: React (Vite). Collect email/webhook feedback, analyze sentiment, store, visualize, and email daily insights.

## Setup
1) Python backend
- Create .env from .env.example and set Mongo and SMTP.
- Optionally set `GEMINI_API_KEY` to enable LLM summarization (model: gemini-2.5-flash-lite).
- Create venv and install:
```
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```
- Run:
```
.\.venv\Scripts\uvicorn backend.app.main:app --reload
```
- Docs: `http://localhost:8000/docs`

2) Frontend
```
cd frontend
npm install
npm run dev
```

## Endpoints
- POST `/webhook/email` JSON: `{ sender, product, message, answers? }`
- POST `/webhook/mailgun` Mailgun payload -> mapped to above
- POST `/webhook/sendgrid` SendGrid payload -> mapped to above
- GET `/products` → list of products
- GET `/feedback/summary/{product}` → summary counts

## Daily Insights
- Scheduler runs 8:00 (INSIGHTS_SCHEDULE_TIME). If `GEMINI_API_KEY` is set, it uses Gemini summarizer; else a built-in summarizer.
- Sends email to `INSIGHTS_RECIPIENT` via SMTP.

## Notes
- Auto-reply email is sent best-effort on ingest if SMTP config is provided.
- Frontend shows a pie chart and product selector, reading from the backend.
