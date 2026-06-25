from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.ai_service import GreenLightAnalyzer
from app.config import get_settings
from app.models import AnalysisReport, AnalyzeRequest, Opportunity
from app.sample_data import get_opportunity, list_opportunities

settings = get_settings()
analyzer = GreenLightAnalyzer(settings)

app = FastAPI(
    title="GreenLight AI API",
    description="AI opportunity decision assistant for Foras Khadra demo opportunities.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str | bool]:
    return {
        "status": "ok",
        "ai_enabled": bool(settings.openai_api_key),
        "model": settings.openai_model if settings.openai_api_key else "demo-fallback",
    }


@app.get("/api/opportunities", response_model=list[Opportunity])
def opportunities() -> list[Opportunity]:
    return list_opportunities()


@app.get("/api/opportunities/{opportunity_id}", response_model=Opportunity)
def opportunity_detail(opportunity_id: str) -> Opportunity:
    opportunity = get_opportunity(opportunity_id)
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found.")
    return opportunity


@app.post("/api/analyze", response_model=AnalysisReport)
def analyze(request: AnalyzeRequest) -> AnalysisReport:
    opportunity = None
    opportunity_text = (request.opportunity_text or "").strip()

    if not opportunity_text:
        if not request.opportunity_id:
            raise HTTPException(status_code=400, detail="Missing opportunity source.")
        opportunity = get_opportunity(request.opportunity_id)
        if not opportunity:
            raise HTTPException(status_code=404, detail="Opportunity not found.")
        opportunity_text = opportunity.description

    return analyzer.analyze(
        opportunity_text=opportunity_text,
        profile=request.profile,
        opportunity=opportunity,
    )

