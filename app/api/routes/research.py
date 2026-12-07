
"""Research endpoints for executing workflows and downloading reports."""

import re

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.api.schemas.research import ResearchRequest, ResearchResponse
from app.services.research_service import execute_research
from app.tools.report.temporary_storage import (
    TEMP_REPORTS_DIR,
    cleanup_expired_runs,
)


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


@router.get("/research/download/{run_id}/{file_format}")
async def download_research_file(run_id: str, file_format: str):
    """Download a generated research report."""

    # Validate the research execution ID.
    if not re.fullmatch(r"[a-f0-9]{32}", run_id):
        raise HTTPException(
            status_code=404,
            detail="Research execution not found.",
        )

    # Map supported formats to their file extensions and MIME types.
    file_types = {
        "markdown": {
            "extension": "md",
            "media_type": "text/markdown",
        },
        "pdf": {
            "extension": "pdf",
            "media_type": "application/pdf",
        },
        "pptx": {
            "extension": "pptx",
            "media_type": (
                "application/vnd.openxmlformats-officedocument."
                "presentationml.presentation"
            ),
        },
    }

    if file_format not in file_types:
        raise HTTPException(
            status_code=404,
            detail="Requested file format not found.",
        )

    # Remove expired research executions before serving the file.
    cleanup_expired_runs()

    run_directory = TEMP_REPORTS_DIR / run_id

    if not run_directory.is_dir():
        raise HTTPException(
            status_code=404,
            detail="Research report has expired or does not exist.",
        )

    extension = file_types[file_format]["extension"]

    matching_files = list(
        run_directory.glob(f"*.{extension}")
    )

    if not matching_files:
        raise HTTPException(
            status_code=404,
            detail="Requested report file not found.",
        )

    file_path = matching_files[0]

    return FileResponse(
        path=file_path,
        filename=file_path.name,
        media_type=file_types[file_format]["media_type"],
    )
