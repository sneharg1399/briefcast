# Briefcast ⚡

> A 2-minute AI-powered morning brief — weather, calendar events, and top headlines —
> summarised by **OpenClaw (clawdbot)** and delivered to your **Telegram** every morning.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        VPS / Docker                         │
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │  React/Nginx │◄──►│  FastAPI     │◄──►│  OpenClaw    │  │
│  │  :80         │    │  :8000       │    │  Gateway     │  │
│  └──────────────┘    └──────┬───────┘    │  :8080       │  │
│                             │            └──────────────┘  │
│               ┌─────────────┼──────────────┐               │
│               ▼             ▼              ▼               │
│       OpenWeatherMap   Google Cal      NewsAPI/RSS         │
│                             │                              │
│                             ▼                              │
│                        Telegram Bot  ◄── APScheduler       │
│                        (6:30 AM)         (daily cron)      │
└─────────────────────────────────────────────────────────────┘
```

**Data flow:**
1. APScheduler fires at 6:30 AM (configurable).
2. FastAPI fetches **weather**, **calendar events**, and **headlines** concurrently.
3. Raw data is sent to the **OpenClaw Gateway** which runs clawdbot on your VPS.
4. clawdbot returns a polished ≤300-word brief.
5. The brief is stored in SQLite and pushed to **Telegram**.
6. The React dashboard lets you preview briefs, trigger them manually, and change settings.

---

## Prerequisites

| Requirement | Notes |
|-------------|-------|
| Docker + Docker Compose | v2+ |
| OpenClaw Gateway | Self-hosted on same VPS (`docker pull clawdbot/gateway`) |
| OpenWeatherMap API key | Free tier — [register here](https://openweathermap.org/appid) |
| NewsAPI key | Free tier — [register here](https://newsapi.org/register) — *or use the RSS fallback (no key needed)* |
| Google Calendar OAuth2 | One-time setup (see below) |
| Telegram bot token & chat ID | [BotFather](https://t.me/BotFather) → `/newbot` |

---

## Quick Start (Local)

```bash
# 1. Clone & enter the repo
git clone https://github.com/you/briefcast.git
cd briefcast

# 2. Configure environment
cp .env.example .env
# Edit .env with your actual keys

# 3. (One-time) Authorise Google Calendar
cd backend
pip install -r requirements.txt
python -c "from services.calendar_service import authorize; import asyncio; asyncio.run(authorize())"
# This opens a browser, logs in, and saves token.json
cd ..

# 4. Start everything
docker compose up --build
```

- **Frontend** → http://localhost
- **API docs** → http://localhost:8000/docs

---

## Google Calendar Setup (OAuth2)

1. Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials).
2. Create a project → enable **Google Calendar API**.
3. Create **OAuth 2.0 credentials** (Desktop app type).
4. Download `credentials.json` and place it in `backend/`.
5. Run the one-time auth command shown above — this writes `token.json`.
6. The token auto-refreshes; you only need to redo this if you revoke access.

---

## OpenClaw Gateway

Briefcast sends data to the Gateway via the **OpenAI-compatible** `/v1/chat/completions` endpoint:

```http
POST http://openclaw:8080/v1/chat/completions
Authorization: Bearer <OPENCLAW_API_KEY>
Content-Type: application/json

{
  "model": "clawdbot",
  "messages": [
    { "role": "system", "content": "...Briefcast system prompt..." },
    { "role": "user",   "content": "...weather + calendar + news data..." }
  ],
  "temperature": 0.7,
  "max_tokens": 512
}
```

Set `OPENCLAW_GATEWAY_URL` in `.env` to your Gateway's address.
Leave `OPENCLAW_API_KEY` blank if your Gateway runs without authentication.

---

## VPS Deployment

```bash
chmod +x deploy.sh
./deploy.sh ubuntu@YOUR_VPS_IP
```

The script rsyncs the project and runs `docker compose up -d --build` on the server.

**Recommended VPS spec:** 1 vCPU / 1 GB RAM (sufficient for clawdbot + FastAPI + Nginx).

---

## Project Structure

```
briefcast/
├── backend/
│   ├── main.py                  # FastAPI app + lifespan (DB init, scheduler)
│   ├── config.py                # Pydantic settings (reads .env)
│   ├── database.py              # Async SQLAlchemy engine
│   ├── models.py                # ORM models (BriefHistory, AppSettings)
│   ├── schemas.py               # Pydantic request/response models
│   ├── scheduler.py             # APScheduler daily job
│   ├── routers/
│   │   ├── brief.py             # POST /api/brief/generate|preview, GET history
│   │   └── settings.py          # GET/PUT /api/settings
│   └── services/
│       ├── weather.py           # OpenWeatherMap fetch
│       ├── calendar_service.py  # Google Calendar fetch
│       ├── news.py              # NewsAPI / Google News RSS
│       ├── openclaw.py          # OpenClaw Gateway integration ← AI brain
│       ├── telegram_service.py  # Telegram Bot delivery
│       └── brief_generator.py  # Orchestrator (fetch → AI → persist → deliver)
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Tab layout (Dashboard | Settings)
│   │   ├── components/
│   │   │   ├── Dashboard.jsx    # Generate/preview, history list
│   │   │   ├── BriefCard.jsx    # Single brief display
│   │   │   ├── ScheduleSettings.jsx  # Editable schedule form
│   │   │   └── Header.jsx
│   │   └── api/briefApi.js      # Axios API client
│   ├── Dockerfile               # Multi-stage build → Nginx
│   └── nginx.conf               # Serves SPA + proxies /api to backend
├── docker-compose.yml           # Orchestrates openclaw, backend, frontend
├── deploy.sh                    # One-command VPS deploy via rsync + SSH
├── .env.example                 # All required environment variables
└── .gitignore
```

---

## Environment Variables Reference

| Variable | Description |
|----------|-------------|
| `OPENCLAW_GATEWAY_URL` | URL of your OpenClaw Gateway (default: `http://localhost:8080`) |
| `OPENCLAW_API_KEY` | Optional Bearer token for Gateway auth |
| `OPENCLAW_MODEL` | Model/agent name (default: `clawdbot`) |
| `OPENWEATHER_API_KEY` | OpenWeatherMap API key |
| `DEFAULT_CITY` | Default city for weather |
| `NEWS_API_KEY` | NewsAPI key (optional — RSS fallback used if blank) |
| `TELEGRAM_BOT_TOKEN` | Token from BotFather |
| `TELEGRAM_CHAT_ID` | Your personal chat ID |
| `BRIEF_HOUR` | Hour to send brief (0–23, default `6`) |
| `BRIEF_MINUTE` | Minute to send brief (0–59, default `30`) |
| `BRIEF_TIMEZONE` | IANA timezone (default `America/New_York`) |

---

## Telegram Bot Setup

1. Message [@BotFather](https://t.me/BotFather) → `/newbot` → follow prompts.
2. Copy the **HTTP API token** → set as `TELEGRAM_BOT_TOKEN`.
3. Start a chat with your bot, then visit `https://api.telegram.org/bot<TOKEN>/getUpdates` to find your chat ID.
4. Set `TELEGRAM_CHAT_ID` to that number (e.g. `123456789`).

---

## License

MIT
