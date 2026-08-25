# Skylark BI — Executive Intelligence Assistant

An executive-level Business Intelligence AI Agent built for **Skylark Drones**. Sourced dynamically from live **Monday.com** boards via GraphQL API, combining **deterministic Python analytics** (to eliminate LLM math hallucinations) with **Google Gemini 2.5/3** reasoning for natural language understanding and executive reporting.

---

## 🌐 Live Product & Architecture Links

- **Main Executive UI (Render)**: [https://skylark-bi-agent-51xt.onrender.com](https://skylark-bi-agent-51xt.onrender.com)
- **FastAPI Backend Service (Railway)**: [https://skylark-bi-agent-production-732f.up.railway.app](https://skylark-bi-agent-production-732f.up.railway.app)

---

## 🌟 Executive Overview

**Skylark BI** provides founders and leadership immediate, conversational access to commercial pipeline and operational work order metrics:

- **Zero Math Hallucinations**: Core financial numbers (Open Pipeline Value, Weighted Pipeline, Outstanding Receivables, At-Risk Work Orders) are calculated deterministically by Python backend algorithms before LLM synthesis.
- **Google Gemini Integration**: Native support for Google's official `google-genai` SDK (`gemini-2.5-flash` / `gemini-3-flash-preview`).
- **Live Monday.com Integration**: Dynamically queries Deals (`5030845532`) and Work Orders (`5030844389`) boards using Monday GraphQL API v2 with cursor pagination (`items_page`) and column ID mapping.
- **Data Quality Auditing**: Tracks dataset completeness (e.g. missing deal values, missing close dates) and presents explicit data quality caveats to leadership.
- **Light Executive Design**: Off-white executive UI palette, structured response cards (Executive Summary, Key Numbers, What Matters, Recommended Actions, Data Notes), and live status indicators (`● Live data`).

---

## 🏗 Architecture & Data Flow

```
User (Browser)
   │
   │ HTTPS
   ▼
Render (React 18 + Vite + Tailwind UI)
   │
   │ REST API (POST /api/chat, GET /api/metrics/summary)
   ▼
Railway (FastAPI Python Backend)
   │
   ├──► Monday Data Service ──► Monday GraphQL API (v2)
   │       │                       │
   │       ▼                       ▼
   │    Normalization Layer     Deals (5030845532) & Work Orders (5030844389)
   │       │
   │       ▼
   │    Deterministic Analytics Engine (Pipeline, AR, Sector Rollups)
   │       │
   └──► Agent Orchestrator ──► Google Gemini API (google-genai SDK)
               │
               ▼
        Structured Executive Answer Card + Metric Evidence + Data Notes
```

---

## 🛠 Tech Stack

- **Frontend**: React 18, Vite, TypeScript, Tailwind CSS, Lucide Icons.
- **Backend**: Python 3.11, FastAPI, Pydantic v2, `google-genai`, `httpx`, `pytest`.
- **Primary LLM**: Google Gemini API (`gemini-2.5-flash` / `gemini-3-flash-preview`).
- **Data Engine**: Monday.com GraphQL API (`api.monday.com/v2`).
- **Deployment**: Render (Frontend) + Railway (FastAPI Backend).

---

## 📁 Project Structure

```
Skylark-BI-Agent/
├── backend/
│   ├── app/
│   │   ├── agent/             # Intent routing & Gemini synthesis (orchestrator.py)
│   │   ├── analytics/         # Deterministic metrics & data quality reports
│   │   ├── models/            # Pydantic v2 domain & API schemas
│   │   ├── normalization/     # Number, date, and status parsers
│   │   ├── services/          # Monday GraphQL client & data cache
│   │   ├── config.py          # Environment settings
│   │   └── main.py            # FastAPI entry point & CORS
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/        # Header, MetricCards, ChatInterface
│   │   ├── services/          # API client (api.ts with safeJsonFetch)
│   │   ├── types/             # TypeScript type definitions
│   │   ├── App.tsx            # Main executive dashboard
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
├── tests/
│   ├── test_backend.py        # Unit tests for normalization & metrics
│   └── test_e2e_queries.py    # Acceptance tests for key user queries
├── .env.example
├── render.yaml
└── README.md
```

---

## 🔑 Environment Variables Setup

### 1. Render (Frontend Environment)
```env
VITE_API_URL=https://skylark-bi-agent-production-732f.up.railway.app
```

### 2. Railway (Backend Environment)
```env
MONDAY_API_TOKEN=your_monday_api_token_here
MONDAY_API_URL=https://api.monday.com/v2
DEALS_BOARD_ID=5030845532
WORK_ORDERS_BOARD_ID=5030844389
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
CORS_ORIGINS=https://skylark-bi-agent-51xt.onrender.com,http://localhost:5173
USE_OFFLINE_DATA=false
```

---

## 🏃 Local Development Setup

### 1. Backend Setup & Run

```bash
# From root directory
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Backend runs at `http://localhost:8000` (Interactive docs at `/docs`).

### 2. Frontend Setup & Run

```bash
# In a new terminal window
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173`.

---

## 🧪 Running Tests

```bash
# Run unit & E2E acceptance tests (17 passed)
$env:USE_OFFLINE_DATA="true"; python -m pytest tests/ -o pythonpath=backend
```

---

## 💡 Key Example Queries

1. *"How is our Energy pipeline looking this quarter?"*
2. *"What is our total open pipeline?"*
3. *"Which sectors have the strongest pipeline?"*
4. *"Where are our biggest work-order risks?"*
5. *"What are our biggest outstanding receivables?"*
6. *"Prepare a leadership update for this quarter."*

---

## 🔒 Security & Privacy

- All API keys (`GEMINI_API_KEY`, `MONDAY_API_TOKEN`) remain backend-only secrets on Railway.
- Secrets are never exposed to the frontend JavaScript bundle or client requests.
