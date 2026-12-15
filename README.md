# News Aggregator

A personalised, distraction-free news reading platform that aggregates articles into a unified feed, supports sticky category filtering, on-demand reading mode, persistent bookmarks and reading history, 3-bullet AI summaries, **Gemini-powered multi-turn Q&A**, and a personalised **Daily Briefing**.

---

## Features

- **Infinite-Scroll Feed** — Cursor-paginated feed (`GET /api/articles`) with `IntersectionObserver` loading in a responsive 1 / 2 / 3-column desktop grid.
- **Sticky Category Tabs** — Filter by `All`, `Tech`, `Finance`, `Global` (GNews world news), and `Sports`, kept in the URL (`?category=`).
- **Reading Mode** — Native `<dialog>` modal with on-demand `trafilatura` full-text extraction, 6-hour retry backoff for blocked pages, preview fallback, and source link.
- **Bookmarks & Reading History** — Per-user MongoDB Atlas persistence with embedded snapshots, bookmark toggling, per-item history removal, and **Clear history**.
- **Auto Summary (3 Bullets)** — `POST /api/articles/{id}/summary` simulates AI latency and condenses articles into 3 bullets that replace the card description.
- **Ask the Article (Multi-Turn Chat)** — Grounded Q&A powered by the **Gemini API** (`gemini-3.5-flash-lite`) with automatic fallback to local stemmed extractive matching when no key is set; conversations persist per article in `localStorage`.
- **Daily Briefing ("Catch me up")** — Five unread stories ranked by reading history affinity and a 24-hour freshness half-life (category-capped at 2, filling remaining slots if needed).
- **Demo Data Labeling** — Seeded demo articles display a **Demo** badge in both the feed and reader modal.

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 19, TypeScript, Vite 6, Tailwind CSS v4, React Router v7 |
| **Server State** | TanStack Query v5 |
| **Backend** | Python 3.12, FastAPI, Uvicorn |
| **Database** | MongoDB Atlas (`pymongo` `AsyncMongoClient`, `tz_aware=True`) |
| **AI Chat** | Google Gemini API (`gemini-3.5-flash-lite`, `x-goog-api-key`) with local extractive fallback |
| **Ingestion & Jobs** | `httpx`, APScheduler `<4` (every 2 hours, persists `lastIngestAt`) |
| **Extraction** | `trafilatura` with SSRF public-IP validation & size cap |
| **Auth & Security** | JWT in `HttpOnly` cookie (`PyJWT`), Argon2 (`pwdlib`), sliding-window rate limiter |
| **CI & Deployment** | GitHub Actions, Docker, Nginx |

---

## Architecture

```mermaid
flowchart LR
    P[NewsAPI / GNews] -->|every 2 h| I[Ingestion job]
    I -->|normalise + dedupe| DB[(MongoDB Atlas)]
    UI[React + Vite UI] <-->|REST /api| API[FastAPI Server]
    API <--> DB
    API -->|on demand| X[Text Extractor]
    X --> S[Publisher Page]
    API -->|multi-turn chat| G[Gemini API]
```

---

## Screenshots

| Home Feed (Desktop Grid) | Reading Mode & Auto Summary |
|---|---|
| ![Home Feed](docs/screenshots/feed.png) | ![Reader Modal](docs/screenshots/reader.png) |

| Ask the Article (Gemini Multi-Turn Chat) | Library & Daily Briefing |
|---|---|
| ![Ask Chat](docs/screenshots/ask-chat.png) | ![Library & Briefing](docs/screenshots/library.png) |

---

## Project Structure

```text
.
├── .github/workflows/ci.yml   # Backend pytest + frontend build CI
├── server/
│   ├── app/
│   │   ├── main.py            # FastAPI app, lifespan, scheduler, /api/health
│   │   ├── config.py          # Pydantic settings + strict JWT_SECRET checks
│   │   ├── db.py              # AsyncMongoClient & indexes
│   │   ├── auth.py            # Register, login, logout, me (HttpOnly JWT)
│   │   ├── ratelimit.py       # Sliding-window rate limiter
│   │   ├── routers/           # articles.py, library.py, ai.py
│   │   └── services/          # normalize.py, ingest.py, extract.py,
│   │                          # summarize.py, ask.py, briefing.py
│   ├── tests/                 # test_core.py, test_api.py
│   ├── seed.py                # Seeds 19 demo articles into MongoDB
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
└── web/
    ├── src/
    │   ├── api.ts
    │   ├── hooks/             # useFeed.ts, useAuth.ts
    │   ├── components/        # Navbar, CategoryTabs, Feed, ArticleCard,
    │   │                      # ReaderModal, AskPanel
    │   └── pages/             # Home, Library, Briefing, Login, NotFound
    ├── Dockerfile
    ├── nginx.conf
    └── vite.config.ts
```

---

## Installation & Local Setup

### Prerequisites

- **Python 3.11+**
- **Node.js LTS**
- **MongoDB Atlas** free M0 cluster (or local MongoDB instance)
- *(Optional)* API keys from [Google AI Studio](https://aistudio.google.com/apikey) (Gemini), [newsapi.org](https://newsapi.org), and [gnews.io](https://gnews.io)

### 1. Clone the repository

```bash
git clone https://github.com/sreeego/news-aggregator.git
cd news-aggregator
```

### 2. Backend setup (`server/`)

```powershell
cd server
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

Edit `server/.env` (never committed — ignored by `.gitignore`):

```ini
MONGO_URI=mongodb+srv://<username>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
MONGO_DB=news
JWT_SECRET=<generate-a-32-plus-char-random-secret>

# Optional live news ingestion (use [] for offline/demo mode)
GNEWS_KEY=
NEWSAPI_KEY=
PROVIDERS=[]

# Optional Gemini multi-turn chat (falls back to extractive mode if blank)
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite

# Set true behind HTTPS in production
COOKIE_SECURE=false
```

Generate a strong `JWT_SECRET`:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Seed 19 demo articles and start the API server:

```powershell
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Interactive OpenAPI docs: `http://localhost:8000/docs`

### 3. Frontend setup (`web/`)

Open a second terminal:

```powershell
cd web
npm install
# If registry.npmjs.org is blocked or resets on your network:
# npm install --registry=https://registry.yarnpkg.com
npm run dev
```

App runs at `http://localhost:5173/`. Vite proxies `/api` to `http://localhost:8000` (same origin, no CORS issues).

---

## API Documentation

### Endpoints

| Method | Path | Auth | Rate Limit | Description |
|---|---|---|---|---|
| `GET` | `/api/health` | No | — | Health check (`{"status": "ok"}`) |
| `POST` | `/api/auth/register` | No | 5 / min | Create user account & set session cookie |
| `POST` | `/api/auth/login` | No | 10 / min | Authenticate user & set session cookie |
| `POST` | `/api/auth/logout` | No | — | Clear session cookie |
| `GET` | `/api/auth/me` | Yes | — | Return current signed-in user |
| `GET` | `/api/articles` | No | — | Cursor-paginated feed (`category`, `cursor`, `limit`) |
| `GET` | `/api/articles/{id}` | No | — | Full extracted article text or snippet fallback |
| `POST` | `/api/articles/{id}/summary` | No | 20 / min | Generate (or return cached) 3-bullet summary |
| `POST` | `/api/articles/{id}/ask` | No | 30 / min | Multi-turn Q&A via Gemini (with extractive fallback) |
| `GET` | `/api/bookmarks` | Yes | — | List saved bookmarks (newest first) |
| `PUT` | `/api/bookmarks/{id}` | Yes | — | Save bookmark (removes `expiresAt` TTL) |
| `DELETE` | `/api/bookmarks/{id}` | Yes | — | Remove bookmark |
| `GET` | `/api/history` | Yes | — | List reading history (newest first) |
| `PUT` | `/api/history/{id}` | Yes | — | Add article to reading history |
| `DELETE` | `/api/history/{id}` | Yes | — | Remove single item from history |
| `DELETE` | `/api/history` | Yes | — | Clear entire reading history |
| `GET` | `/api/briefing` | Yes | — | Return 5 personalised unread stories |

### Example Payloads

**`GET /api/articles?category=tech&limit=12`**

```json
{
  "items": [
    {
      "id": "665f...",
      "title": "Open-Source Battery Models Double Grid Storage Forecasts",
      "description": "Engineers released an open benchmark...",
      "imageUrl": "https://picsum.photos/seed/battery/800/450",
      "source": "Tech Chronicle",
      "provider": "seed",
      "url": "https://example.com/news/open-source-battery-models",
      "categories": ["tech"],
      "publishedAt": "2026-12-15T06:30:00+00:00"
    }
  ],
  "nextCursor": "MjAyNi0xMi0xNVQwNjozMDowMHw2NjVmLi4u"
}
```

**`POST /api/articles/{id}/ask`**

Request:

```json
{
  "question": "What license is it under?",
  "history": [
    { "role": "user", "text": "What did engineers release?" },
    { "role": "assistant", "text": "An open benchmark for grid-scale storage." }
  ]
}
```

Response:

```json
{
  "found": true,
  "answer": "MIT license.",
  "mode": "gemini"
}
```

---

## Testing & CI

```powershell
# Backend unit & API tests (18 tests)
cd server
$env:JWT_SECRET="test-secret-for-verification-only-123456"
.\.venv\Scripts\python.exe -m pytest -v

# Frontend TypeScript check & production build
cd web
npm run build
```

GitHub Actions (`.github/workflows/ci.yml`) runs both backend `pytest` and frontend `npm ci && npm run build` on pushes and pull requests to `main`.

---

## Deployment

- **Backend (`server/Dockerfile`)**: Runs FastAPI with a single Uvicorn worker (`--workers 1`) so APScheduler executes once.
- **Frontend (`web/Dockerfile` + `web/nginx.conf`)**: Builds the Vite SPA and serves it via Nginx, proxying `/api/` to the backend service.
- **Production notes**: Set `COOKIE_SECURE=true` behind HTTPS, use a strong unique `JWT_SECRET`, and configure MongoDB Atlas Network Access accordingly.

---

## Security Notes

- API keys (`GNEWS_KEY`, `NEWSAPI_KEY`, `GEMINI_API_KEY`) and `JWT_SECRET` stay strictly server-side in `.env` (git-ignored).
- Startup refuses the `.env.example` placeholder or any `JWT_SECRET` shorter than 32 characters.
- Passwords are hashed with **Argon2**; sessions use `HttpOnly`, `SameSite=Lax` JWT cookies.
- Gemini key is passed via the `x-goog-api-key` header (never in URLs); news ingestion logs only HTTP status codes / exception types.
- Article extraction blocks non-public IPs (including IPv4-mapped IPv6), disables automatic redirects, checks `Content-Type`, and caps responses at 2 MB.

---

## Author

- **sreeego** — [GitHub](https://github.com/sreeego/news-aggregator)
