import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from app.config import settings
from app.models.api import ChatRequest, ChatResponse, HealthResponse
from app.services.data_service import data_service
from app.analytics.metrics import get_pipeline_metrics, get_operations_metrics, get_cross_board_metrics
from app.agent.orchestrator import orchestrator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("main")

app = FastAPI(
    title="Skylark Drones AI Business Intelligence Agent",
    description="Executive BI Assistant powered by Monday.com GraphQL API & OpenAI",
    version="1.0.0"
)

# CORS middleware configuration
cors_origins = [o for o in settings.CORS_ORIGINS if o != "*"]
if "https://skylark-bi-agent-51xt.onrender.com" not in cors_origins:
    cors_origins.append("https://skylark-bi-agent-51xt.onrender.com")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_origin_regex=r"https://.*\.onrender\.com|https://.*\.up\.railway\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception):
    logger.error(f"Global unhandled exception on {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": f"Server processing error: {str(exc)}"}
    )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    deals_count = len(data_service._deals_cache) if data_service._deals_cache is not None else 0
    work_orders_count = len(data_service._work_orders_cache) if data_service._work_orders_cache is not None else 0
    return HealthResponse(
        status="healthy",
        monday_connected=bool(settings.MONDAY_API_TOKEN),
        gemini_configured=bool(settings.GEMINI_API_KEY),
        openai_configured=bool(settings.OPENAI_API_KEY),
        llm_configured=bool(settings.GEMINI_API_KEY or settings.OPENAI_API_KEY),
        deals_count=deals_count,
        work_orders_count=work_orders_count
    )

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    
    result = await orchestrator.process_query(request.message)
    return ChatResponse(**result)

@app.get("/api/metrics/summary")
async def metrics_summary():
    deals, work_orders, dq_report = await data_service.get_data()
    pipeline = get_pipeline_metrics(deals)
    operations = get_operations_metrics(work_orders)
    cross = get_cross_board_metrics(deals, work_orders)
    return {
        "pipeline": pipeline,
        "operations": operations,
        "cross_board": cross,
        "data_quality": dq_report.model_dump()
    }

@app.get("/api/metrics/pipeline")
async def metrics_pipeline(sector: str = None, quarter: str = None):
    deals, _, _ = await data_service.get_data()
    return get_pipeline_metrics(deals, sector_filter=sector, quarter_filter=quarter)

@app.get("/api/metrics/operations")
async def metrics_operations(sector: str = None):
    _, work_orders, _ = await data_service.get_data()
    return get_operations_metrics(work_orders, sector_filter=sector)

@app.get("/api/data-quality")
async def data_quality_endpoint():
    _, _, dq_report = await data_service.get_data()
    return dq_report.model_dump()

# Mount React static files in production if dist directory exists
frontend_dist = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist"))
if os.path.exists(frontend_dist):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_react_app(full_path: str):
        if full_path.startswith("api") or full_path == "health":
            raise HTTPException(status_code=404, detail="Not Found")
        file_path = os.path.join(frontend_dist, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dist, "index.html"))
