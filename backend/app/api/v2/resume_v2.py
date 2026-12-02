from typing import Any, Dict, Optional

from app.services.evaluation_engine import evaluation_engine
from app.services.portfolio_service import PortfolioService
from app.services.resume_parser import ResumeParser
from app.services.version_control_service import VersionControlService
from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

router = APIRouter(prefix="/resume", tags=["Resume API v2"])


class VersionCompareRequest(BaseModel):
    v1_text: str
    v2_text: str


class LiveATSRequest(BaseModel):
    resume_text: str
    job_description: Optional[str] = None


class PortfolioGenerateRequest(BaseModel):
    theme: Optional[str] = "dark"
    resume_data: Dict[str, Any]


@router.post("/compare-versions")
def compare_resume_versions(request: VersionCompareRequest):
    return VersionControlService.compare_versions(request.v1_text, request.v2_text)


@router.post("/live-ats-score")
def live_ats_score(request: LiveATSRequest):
    raw_text = request.resume_text or ""
    sections = ResumeParser.identify_sections(raw_text)
    eval_result = evaluation_engine.evaluate_resume(
        raw_text,
        parsed_sections=sections,
        job_description_text=request.job_description,
    )
    return {
        "filename": "Direct_Text_Evaluation.txt",
        "ats_score": eval_result["ats_score"],
        "rating": eval_result["rating"],
        "skills_found": eval_result["skills_found"],
        "missing_skills": eval_result["missing_skills"],
        "strengths": eval_result["strengths"],
        "suggestions": eval_result["recommendations"],
        "career_suggestions": eval_result["career_suggestions"],
        "section_scores": eval_result["section_scores"],
        "explainable_breakdown": eval_result["explainable_breakdown"],
        "audit_checks": eval_result["audit_checks"],
        "red_flags": eval_result["red_flags"],
        "industry_classification": eval_result["industry_classification"],
        "parsed_sections": sections,
        "word_count": eval_result["word_count"],
        "metrics_count": eval_result["metrics_count"],
        "job_match": eval_result["job_match"],
    }


@router.post("/portfolio-html", response_class=HTMLResponse)
def generate_portfolio_html(request: PortfolioGenerateRequest):
    html = PortfolioService.generate_portfolio_html(request.resume_data, theme=request.theme or "dark")
    return HTMLResponse(content=html)
