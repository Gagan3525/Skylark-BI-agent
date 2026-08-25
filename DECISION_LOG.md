# Architectural & Engineering Decision Log — Skylark BI Agent

## 1. Executive Summary & Key Assumptions
- **Dataset Non-Uniqueness**: Deal names in Deals and Work Orders boards do not provide a guaranteed globally unique common key. Therefore, cross-board joins are performed using normalized deal names cautiously, and potential ambiguity is disclosed in the data quality report.
- **Categorical Probability Mapping**: Deals board uses categorical closure probabilities (High/Medium/Low). These are explicitly mapped to deterministic percentages (High = 80%, Medium = 50%, Low = 20%) and flagged as inferred in metrics output.
- **Runtime Data Source**: Production data is retrieved dynamically via Monday.com GraphQL API. Sample Excel files are used exclusively for schema reference during offline development/testing.

## 2. Architecture Decisions: React (Vite) + FastAPI
- **Choice of Stack**: Selected FastAPI (Python) and React (TypeScript + Vite) over Node/Express or MERN. Python provides superior libraries for statistical manipulation, date/numeric normalization, and direct integration with the official OpenAI SDK.
- **Single Web Service Deployment**: FastAPI is configured to serve static React production assets (`/frontend/dist`), enabling zero-headache deployment as a single web service on platforms like Render or Railway.

## 3. Separation of Deterministic Analytics & LLM Reasoning
- **Core Principle**: The LLM must NEVER calculate financial totals, weighted pipeline figures, or status counts, preventing numerical hallucinations.
- **Python Engine**: All filtering, grouping, sums, weighted calculations ($Value \times Probability$), date range comparisons, and receivables rankings are computed in Python code.
- **OpenAI Agent Role**: The LLM is supplied with pre-computed deterministic JSON metrics and data quality context. Its role is strictly intent extraction, query routing, executive narrative synthesis, and leadership report generation.

## 4. Monday.com GraphQL API Integration
- **GraphQL Pagination**: Implemented `items_page (limit: 100)` and `next_items_page (limit: 100, cursor: $cursor)` cursor-based pagination to handle boards exceeding single-query limits.
- **Dynamic Field Mapping**: Rather than hardcoding volatile Monday column IDs (e.g. `text0`, `numbers3`), the normalizer matches column titles dynamically (e.g. "Masked Deal value", "Close Date (A)").

## 5. Data Normalization & Missing Data Strategy
- **Numbers**: Strips currency symbols (`$`, `₹`), commas (`1,20,000`), whitespace, and handles invalid strings (`N/A`, `null`, `-`).
- **Dates**: Standardizes ISO strings, DD/MM/YYYY, and datetime objects into naive UTC datetimes with quarter calculation helpers (`YYYY-QX`).
- **Data Quality as First-Class Concern**: Tracks total records vs usable records. Reports explicit caveats (e.g., *"Pipeline value is based on 165 of 346 deals because 181 deals have no usable deal value."*).

## 6. Error Handling & Security
- **API Security**: Secrets (`MONDAY_API_TOKEN`, `OPENAI_API_KEY`) are read strictly from environment variables on the backend. Frontend code never accesses API keys.
- **Resilience**: If OpenAI API or Monday API fails or token is missing, the backend returns graceful deterministic fallbacks without dumping raw stack traces.

## 7. Trade-offs & Future Enhancements
- **5-Hour Time Constraint**: Focused on robust core end-to-end data pipeline, deterministic engine, and polished conversational UI.
- **Future Improvements**:
  1. Automated sync webhooks from Monday.com.
  2. Persistent vector cache for semantic query routing.
  3. Advanced fuzzy matching for cross-board customer entity resolution.

## 8. AI Tools Used
- Developed pair-programming with Antigravity AI coding assistant for rapid scaffolding, metric verification, and test execution.
