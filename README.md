# Skylark BI Agent — AI-Powered Business Intelligence Assistant

An AI-powered Business Intelligence agent designed for founders and executives at Skylark Drones. Converts natural language queries into real-time, deterministic financial and operational analysis sourced dynamically from Monday.com via GraphQL.

---

## 🌟 Overview

The **Skylark BI Agent** connects founders directly to live deal funnels and operational work order trackers. It combines **deterministic Python analytics** (to prevent LLM math hallucinations) with **OpenAI GPT reasoning** (for natural language understanding and executive report generation).

---

## 🚀 Features

- **Live Monday.com Integration**: Dynamically queries Deals and Work Orders boards using Monday GraphQL API v2 with cursor pagination.
- **Deterministic Analytics Engine**: Python-driven calculations for Pipeline Value, Weighted Pipeline, Sector Concentration, Outstanding Receivables, and Operational Risk.
- **First-Class Data Quality Tracking**: Audits dataset missingness and explicitly states caveats (e.g., *"Pipeline value is based on 165 of 346 deals due to missing values"*).
- **Conversational Executive Interface**: Modern React dashboard featuring interactive chat, metric cards, suggested prompt pills, and data quality drawer.
- **Leadership Update Generator**: Generates comprehensive executive summaries breaking down sales funnels, operational health, top risks, and commercial opportunities.

---

## 🏗 Architecture

```
React UI (Vite + TypeScript)
   │
   │ HTTP POST /api/chat
   ▼
FastAPI (Python Backend)
   │
   ├──────► Monday Data Service ──► Monday GraphQL API (v2)
   │           │                        │
   │           ▼                        ▼
   │        Normalization Layer     Deals (5030845532) & Work Orders (5030844389)
   │           │
   │           ▼
   │        Deterministic Metrics Engine
   │           │
   └──────► Agent Orchestrator ──► OpenAI API (GPT-4o-mini)
               │
               ▼
        Final Executive Answer + Metric Evidence + Data Quality Caveats
```

---

## 🛠 Tech Stack

- **Frontend**: React 18, Vite, TypeScript, Tailwind CSS, Lucide Icons.
- **Backend**: Python 3.11, FastAPI, Pydantic v2, httpx, OpenAI Python SDK, Pytest.
- **Data Source**: Monday.com GraphQL API (`api.monday.com/v2`).
- **Deployment**: FastAPI static asset mounting (`/frontend/dist`) for single web service hosting on Render/Railway.

---

## 📁 Project Structure

```
Skylark-BI-Agent/
├── backend/
│   ├── app/
│   │   ├── agent/             # Intent routing & OpenAI synthesis
│   │   ├── analytics/         # Deterministic metrics & data quality reports
│   │   ├── models/            # Pydantic domain & API schemas
│   │   ├── normalization/     # Number, date, and status parsers
│   │   ├── services/          # Monday GraphQL client & cache manager
│   │   ├── config.py          # Environment settings
│   │   └── main.py            # FastAPI entry point
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/        # Header, MetricCards, ChatInterface
│   │   ├── services/          # API client
│   │   ├── types/             # TypeScript type definitions
│   │   ├── App.tsx            # Main dashboard component
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
├── tests/
│   ├── test_backend.py        # Unit tests for normalization & metrics
│   └── test_e2e_queries.py    # Acceptance tests for key user queries
├── .env.example
├── .gitignore
├── DECISION_LOG.md
├── render.yaml
└── README.md
```

---

## 🔧 Monday.com Setup

1. **Workspace**: `Skylark-BI-Agent`
2. **Deals Board ID**: `5030845532`
3. **Work Orders Board ID**: `5030844389`
4. **API Token**: Generate a personal API token in Monday.com under **Admin -> API**.

---

## 🔑 Environment Variables

Copy `.env.example` to `.env`:

```bash
MONDAY_API_TOKEN=your_monday_api_token_here
DEALS_BOARD_ID=5030845532
WORK_ORDERS_BOARD_ID=5030844389
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

---

## 🏃 Running Locally

### 1. Backend Setup & Run

```bash
# From root directory
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Backend will run at: `http://localhost:8000` (Swagger docs at `/docs`).

### 2. Frontend Setup & Run

```bash
# Open a new terminal from root directory
cd frontend
npm install
npm run dev
```
Frontend will run at: `http://localhost:5173`.

### 3. Run Production Build (Single Web Service)

```bash
# Build frontend
cd frontend
npm run build

# Run FastAPI (serves backend API + built frontend)
cd ../backend
uvicorn app.main:app --port 8000
```
Visit `http://localhost:8000` to view the full production application.

---

## 🧪 Running Tests

```bash
# Run unit & E2E acceptance tests
python -m pytest tests/ -o pythonpath=backend
```

---

## 💡 Example Queries Supported

1. `"How's our pipeline looking for the energy sector this quarter?"`
2. `"What is our total open pipeline?"`
3. `"Which sectors have the strongest pipeline?"`
4. `"Where are deals getting stuck in the funnel?"`
5. `"What are our biggest outstanding receivables?"`
6. `"Which work orders are at risk?"`
7. `"Prepare a leadership update for this quarter."`

---

## 🚀 Deployment

The repository includes a ready `render.yaml` manifest.

To deploy on **Render**:
1. Connect this repository to Render.
2. Select **New Web Service**.
3. Render automatically picks up `render.yaml`.
4. Set `MONDAY_API_TOKEN` and `OPENAI_API_KEY` in Render secret settings.

---

## 🔒 Security & Guidelines Compliance

- Secrets (`MONDAY_API_TOKEN`, `OPENAI_API_KEY`) are read strictly from backend environment variables.
- Never committed to source control (`.gitignore` configured).
- OpenAI API key is never exposed to browser code.
