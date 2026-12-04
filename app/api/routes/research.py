"""Research endpoint for executing AI-powered research workflows."""

from fastapi import APIRouter

from app.api.schemas.research import ResearchRequest, ResearchResponse
from app.services.research_service import execute_research

from fastapi import APIRouter, HTTPException


router = APIRouter()


@router.post(
    "/research",
    response_model=ResearchResponse,
)
async def create_research(request: ResearchRequest):
    """Execute a research workflow and return the generated results."""
    try:
        result = await execute_research(
            objective=request.objective,
            requested_formats=request.requested_formats,
        )

        return result

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while executing the research.",
        )