"""
FastAPI application for Research Rabbit.
Serves the frontend and exposes the research brief generation API.
"""

from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, field_validator

from .researcher import generate_research_brief

app = FastAPI(
    title="Research Rabbit API",
    description="AI research assistant — deep research briefs with competing perspectives and knowledge gaps",
    version="1.0.0"
)

frontend_dir = Path(__file__).parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")


class ResearchRequest(BaseModel):
    question: str
    depth: Literal["quick", "standard", "deep"] = "standard"

    @field_validator("question")
    @classmethod
    def question_must_be_valid(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 10:
            raise ValueError("Research question must be at least 10 characters")
        if len(v) > 500:
            raise ValueError("Research question must be under 500 characters")
        return v


class KeyFinding(BaseModel):
    finding: str
    evidence_quality: str
    explanation: str


class Perspective(BaseModel):
    perspective: str
    proponents: str
    core_argument: str
    key_evidence: str


class KnowledgeGap(BaseModel):
    gap: str
    significance: str
    difficulty: str


class NextStep(BaseModel):
    step: str
    rationale: str
    resource_type: str


class ResearchResponse(BaseModel):
    question: str
    brief_summary: str
    key_findings: list[KeyFinding]
    competing_perspectives: list[Perspective]
    knowledge_gaps: list[KnowledgeGap]
    recommended_next_steps: list[NextStep]
    key_concepts: list[str]
    confidence_level: str
    temporal_note: str


@app.get("/")
async def serve_frontend():
    index_path = frontend_dir / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"message": "Research Rabbit API running. Frontend not found."}


@app.post("/api/research", response_model=ResearchResponse)
async def research(request: ResearchRequest):
    """
    Generate a structured research brief for a given question.
    Covers key findings, competing perspectives, evidence quality,
    knowledge gaps, and recommended next steps.
    """
    try:
        result = generate_research_brief(request.question, request.depth)
        return ResearchResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Research failed: {str(e)}")


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "research-rabbit"}
