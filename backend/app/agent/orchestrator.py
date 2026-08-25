import json
import logging
import asyncio
from typing import Dict, Any, List, Optional
from app.config import settings
from app.services.data_service import data_service
from app.analytics.metrics import get_pipeline_metrics, get_operations_metrics, get_cross_board_metrics

logger = logging.getLogger("orchestrator")

SYSTEM_PROMPT = """You are Skylark BI, an executive intelligence assistant for Skylark Drones founders and executive leadership.

CRITICAL DIRECTIVES:
1. All core numbers, revenue figures, deal counts, and percentages in the CONTEXT were deterministically calculated by the Python backend engine. Do NOT invent, recalculate, or alter these numbers.
2. Structure your executive answers clearly using standard headers:
   - **EXECUTIVE SUMMARY**: A 1-2 sentence high-level synthesis.
   - **KEY NUMBERS**: Bulleted key financial/count metrics.
   - **WHAT MATTERS**: Core trends, bottlenecks, or operational risks.
   - **RECOMMENDED ACTION**: 1-2 clear strategic steps for leadership.
   - **DATA NOTE**: Mention data quality constraints if present.
3. Keep the tone executive, calm, confident, and data-driven.
4. Format currency clearly (e.g. ₹12.4 Cr or ₹12,40,000).
5. Never expose technical implementation details (such as GraphQL, database queries, Python code, or API keys).
"""

class AgentOrchestrator:
    def __init__(self):
        self.gemini_configured = bool(settings.GEMINI_API_KEY)
        self.openai_configured = bool(settings.OPENAI_API_KEY)
        
        if self.gemini_configured:
            try:
                from google import genai
                self.genai_client = genai.Client(api_key=settings.GEMINI_API_KEY)
            except Exception as e:
                logger.error(f"Failed to initialize google-genai SDK: {e}")
                self.gemini_configured = False

        if self.openai_configured:
            try:
                from openai import AsyncOpenAI
                self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI SDK: {e}")
                self.openai_configured = False

    async def process_query(self, user_message: str) -> Dict[str, Any]:
        msg_lower = user_message.lower().strip()
        
        # 1. Fetch data from Monday.com / Data Service
        deals, work_orders, dq_report = await data_service.get_data()

        # Ambiguous input checking
        ambiguous_queries = ["what is the revenue", "how are we doing", "show me the pipeline", "revenue", "how is business"]
        if len(msg_lower) < 4 or msg_lower in ("hi", "hello", "help", "sales") or msg_lower in ambiguous_queries:
            return {
                "answer": "Welcome to **Skylark BI**. Please specify if you would like to analyze open pipeline value, weighted pipeline by sector, billed vs collected revenue, outstanding receivables, or a leadership update.",
                "metrics": {},
                "data_quality": dq_report.model_dump(),
                "sources": ["Live Monday.com Data"],
                "assumptions": [],
                "clarification_needed": "Would you like an analysis of open pipeline, revenue, sector breakdown, work orders, or a leadership update?"
            }

        # Out-of-scope query checking
        if any(k in msg_lower for k in ["ebitda", "profit margin", "net profit", "definitely be next year", "stock price"]):
            return {
                "answer": "### Out-of-Scope Data Notice\n\nThe available Skylark operational datasets (Deals & Work Orders) track deal funnels, contract values, billing, and collection status, but **do not contain EBITDA margins, cost of goods sold (COGS), or multi-year financial forecasts**.\n\nTherefore, exact EBITDA margins or guaranteed future revenue forecasts cannot be computed from the current commercial datasets.",
                "metrics": {},
                "data_quality": dq_report.model_dump(),
                "sources": ["Live Monday.com Data"],
                "assumptions": ["Dataset is restricted to commercial deal funnel and operational work order records."],
                "clarification_needed": None
            }

        # 2. Extract sector / quarter filters
        sector_filter = None
        for sec in ["energy", "mining", "infrastructure", "renewables", "utilities", "agriculture", "power", "solar"]:
            if sec in msg_lower:
                sector_filter = sec.capitalize()
                break

        quarter_filter = None
        if "this quarter" in msg_lower or "q3" in msg_lower:
            quarter_filter = "2025-Q3"
        elif "next quarter" in msg_lower or "q4" in msg_lower:
            quarter_filter = "2025-Q4"

        # 3. Calculate deterministic metrics
        is_leadership_update = any(k in msg_lower for k in ["leadership update", "executive update", "board update", "quarterly update"])
        is_pipeline_query = any(k in msg_lower for k in ["pipeline", "deal", "funnel", "win rate", "stage", "closing", "opportunity"])
        is_receivables_query = any(k in msg_lower for k in ["receivable", "billing", "collection", "due", "ar", "unbilled", "invoice"])
        is_risk_ops_query = any(k in msg_lower for k in ["work order", "execution", "delay", "stuck", "risk", "operation", "bottleneck"])

        pipeline_res = get_pipeline_metrics(deals, sector_filter=sector_filter, quarter_filter=quarter_filter)
        ops_res = get_operations_metrics(work_orders, sector_filter=sector_filter)
        cross_res = get_cross_board_metrics(deals, work_orders)

        context_data = {
            "query": user_message,
            "detected_filters": {"sector": sector_filter, "quarter": quarter_filter},
            "pipeline_metrics": pipeline_res,
            "operations_metrics": ops_res,
            "cross_board_metrics": cross_res,
            "data_quality_report": dq_report.model_dump()
        }

        sources = ["Based on live Monday.com data"]
        assumptions = [
            "Closure probabilities for categorical levels (High/Med/Low) mapped to 80%/50%/20%.",
            "Cross-board items joined on normalized deal name.",
        ]

        # 4. Generate Answer via Gemini (Preferred) -> OpenAI (Fallback) -> Deterministic Engine
        prompt = f"Executive Query: {user_message}\n\nDeterministic Metrics Context:\n{json.dumps(context_data, indent=2, default=str)}"

        # Try Gemini API first
        if settings.LLM_PROVIDER == "gemini" and self.gemini_configured:
            try:
                from google.genai import types
                model_name = settings.GEMINI_MODEL or "gemini-2.5-flash"
                response = await asyncio.to_thread(
                    self.genai_client.models.generate_content,
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        temperature=0.2
                    )
                )
                answer = response.text or "No response generated by Gemini."
                return {
                    "answer": answer,
                    "metrics": context_data,
                    "data_quality": dq_report.model_dump(),
                    "sources": sources,
                    "assumptions": assumptions,
                    "clarification_needed": None
                }
            except Exception as e:
                logger.error(f"Gemini API execution error: {e}")

        # Try OpenAI API second if configured
        if self.openai_configured:
            try:
                model_name = settings.OPENAI_MODEL or "gpt-4o-mini"
                completion = await self.openai_client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.2
                )
                answer = completion.choices[0].message.content or "No response generated."
                return {
                    "answer": answer,
                    "metrics": context_data,
                    "data_quality": dq_report.model_dump(),
                    "sources": sources,
                    "assumptions": assumptions,
                    "clarification_needed": None
                }
            except Exception as e:
                logger.error(f"OpenAI API execution error: {e}")

        # Deterministic fallback response
        answer = self._generate_rule_based_fallback(user_message, context_data)
        return {
            "answer": answer,
            "metrics": context_data,
            "data_quality": dq_report.model_dump(),
            "sources": sources,
            "assumptions": assumptions,
            "clarification_needed": None
        }

    def _generate_rule_based_fallback(self, query: str, data: Dict[str, Any]) -> str:
        pipe = data["pipeline_metrics"]
        ops = data["operations_metrics"]
        dq = data["data_quality_report"]

        total_pipe = pipe['total_pipeline_value']
        if total_pipe >= 10000000:
            formatted_pipe = f"₹{total_pipe / 10000000:.2f} Cr"
        else:
            formatted_pipe = f"₹{total_pipe:,.2f}"

        return f"""### EXECUTIVE SUMMARY

Total open pipeline stands at **{formatted_pipe}** across **{pipe['open_deals_count']} open deals**, with **₹{ops['total_receivables']:,.2f}** in outstanding receivables.

### KEY NUMBERS

- **Open Pipeline**: {formatted_pipe} ({pipe['open_deals_count']} deals)
- **Weighted Pipeline**: ₹{pipe['weighted_pipeline_value']:,.2f}
- **Billed Value**: ₹{ops['total_billed_value']:,.2f}
- **Collected Amount**: ₹{ops['total_collected_amount']:,.2f}
- **Work Orders at Risk**: {ops['at_risk_count']}

### WHAT MATTERS

- **Pipeline Concentration**: Values calculated from {pipe['open_deals_usable_value_count']} usable deal records.
- **Receivables & Operations**: Outstanding receivables total ₹{ops['total_receivables']:,.2f} across active work orders.

### RECOMMENDED ACTION

Review high-value deals in negotiation stages and prioritize receivables collection for overdue accounts.

> **DATA NOTE**: {dq['overall_caveats'][0] if dq['overall_caveats'] else 'Some records contain incomplete values.'}
"""

orchestrator = AgentOrchestrator()
