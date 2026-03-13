# 🎙️ EchoLog — AI-Powered Meeting & Voice Journal

> Transform raw meeting notes and voice journals into structured, actionable insights powered by AI.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Node 20+](https://img.shields.io/badge/node-20+-green.svg)](https://nodejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110-teal.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org/)

## 🚀 What is EchoLog?

EchoLog is a full-stack web application that lets individuals and teams:

- **Paste or type** meeting transcripts, voice journal entries, or freeform notes
- **Auto-extract** action items, key decisions, and follow-ups via AI
- **Track sentiment** and emotional patterns over time with visualisations
- **Search semantically** across all past entries using vector similarity
- **Receive daily digests** summarising your week's key themes and open tasks

### Why EchoLog in 2026?

BCG & Forbes (2026) highlight *agentic AI for productivity* and *mental-wellness integration* as the fastest-growing enterprise software categories. EchoLog sits at that intersection — turning the noisy stream of meetings and personal reflections into actionable intelligence.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📝 Entry ingestion | Paste text, upload `.txt`/`.md`, or type freeform |
| 🤖 AI extraction | Action items, decisions, participants, topics via LLM |
| 💭 Sentiment timeline | Daily/weekly mood trend chart |
| 🔍 Semantic search | Find past entries by meaning, not just keywords |
| 📬 Daily digest | Scheduled summary of open tasks |
| 🔐 Auth | JWT + bcrypt |
| 📊 Dashboard | Charts, stats, recent entries |
| 🌐 REST API | Full OpenAPI 3.0 documentation |

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────┐
│                    Frontend (Next.js 14)              │
│  /dashboard  /entries  /search  /settings  /digest   │
└────────────────────┬─────────────────────────────────┘
                     │ HTTPS / REST
┌────────────────────▼─────────────────────────────────┐
│              Backend API (FastAPI)                    │
│  /api/entries  /api/search  /api/insights  /api/auth  │
└──────┬──────────────┬──────────────┬─────────────────┘
       │              │              │
┌──────▼──────┐ ┌─────▼──────┐ ┌────▼────────────────┐
│  PostgreSQL  │ │   Redis    │ │  AI Services         │
│  (entries,  │ │  (cache,   │ │  (OpenAI / Ollama,   │
│   users,    │ │   queue)   │ │   pgvector search)   │
│   vectors)  │ └────────────┘ └─────────────────────┘
└─────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14, TypeScript, Tailwind CSS, Recharts |
| Backend | Python 3.11, FastAPI, Pydantic v2, SQLAlchemy 2 |
| Database | PostgreSQL 16 + pgvector extension |
| Cache/Queue | Redis 7 |
| AI | OpenAI GPT-4o-mini (swappable to local Ollama) |
| Auth | JWT (HS256) + bcrypt |
| Containerisation | Docker + Docker Compose |
| CI/CD | GitHub Actions |

---

## 📦 Installation

### Prerequisites

- Docker & Docker Compose v2+
- (Optional) Node 20+ and Python 3.11+ for local dev

### Quick Start (Docker)

```bash
git clone https://github.com/YOUR_ORG/daily-app-2026-03-13-echolog.git
cd daily-app-2026-03-13-echolog

cp .env.example .env
# Edit .env: set OPENAI_API_KEY, SECRET_KEY, etc.

docker-compose up --build
# App: http://localhost:3000 | API docs: http://localhost:8000/docs
```

### Local Dev

```bash
# Backend
cd src/api && pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend (separate terminal)
cd frontend && npm install && npm run dev
```

---

## ⚙️ Configuration

Copy `.env.example` to `.env`:

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `REDIS_URL` | Redis URL |
| `OPENAI_API_KEY` | OpenAI API key (required unless using Ollama) |
| `SECRET_KEY` | JWT signing secret (32+ chars) |
| `AI_PROVIDER` | `openai` or `ollama` |
| `OLLAMA_BASE_URL` | Local Ollama base URL |

---

## 🧪 Testing

```bash
# Backend
cd src/api && pytest tests/ -v --cov=. --cov-report=term-missing

# Frontend
cd frontend && npm test
```

---

## 📚 API Reference

Full docs at `/docs` (Swagger UI) after starting the backend.

### Key Endpoints

```
POST /api/auth/register      Register new user
POST /api/auth/login         Login → JWT token
POST /api/entries            Create entry (triggers AI analysis)
GET  /api/entries            List entries (paginated)
GET  /api/entries/{id}       Get entry with AI insights
DELETE /api/entries/{id}     Delete entry
POST /api/search             Semantic search
GET  /api/insights/sentiment Sentiment timeline
GET  /api/insights/actions   All open action items
```

---

## ⚠️ Known Limitations

- Audio transcription not yet implemented (text input only — Whisper integration on roadmap)
- pgvector requires PostgreSQL 15+ (Docker handles this automatically)
- SMTP digest requires valid SMTP credentials
- Ollama integration is stubbed; set `AI_PROVIDER=ollama` in `.env` to enable

---

## 📜 License

MIT — see [LICENSE](LICENSE).

---

*Generated by OpenClaw Daily App Generator — 2026-03-13*
