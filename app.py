from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import os

from models.request_models import AnalyticsRequest
from services.analytics_service import AnalyticsService

from data.kibana_loader import KibanaLoader
from data.quantum_loader import QuantumMetricLoader
from data.sitecatalyst_loader import SiteCatalystLoader
from data.qualtrics_loader import QualtricsLoader
from data.unified_repository import UnifiedSessionRepository
from ai.ai_agent import ai_analytics

app = FastAPI()


loaders = [
    KibanaLoader("raw_data/kibana_order_flow_logs.csv"),
    QuantumMetricLoader("raw_data/quantum_metric_page_logs_raw.csv"),
    SiteCatalystLoader("raw_data/sitecatalyst_logs_raw.csv"),
    QualtricsLoader("raw_data/qualtrics_data_synthetic.csv")
]

repository = UnifiedSessionRepository(loaders)
analytics_service = AnalyticsService(repository)


@app.post("/analyze")
async def analyze(request: AnalyticsRequest):
    # Use AI to extract intent, page, and device from the query
    parsed = await ai_analytics.extract_intent(request.query)

    # Convert Pydantic model to dict for compatibility with AnalyticsService
    return await analytics_service.handle_request(parsed.model_dump())


@app.get("/", response_class=HTMLResponse)
def read_root():
    with open("static/index.html", "r") as f:
        return f.read()
