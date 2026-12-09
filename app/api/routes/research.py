
"""Research endpoints for executing workflows and downloading reports."""

import re

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

import asyncio
import json

from contextlib import suppress
from fastapi.responses import StreamingResponse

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

@router.post("/research/stream")
async def create_research_stream(request: ResearchRequest):
    """Execute a research workflow and stream progress events."""

    event_queue = asyncio.Queue()

    async def execute_workflow():
        try:
            result = await execute_research(
                objective=request.objective,
                requested_formats=request.requested_formats,
                event_queue=event_queue,
            )

            await event_queue.put({
                "event": "research_completed",
                "data": result,
            })

        except Exception:
            await event_queue.put({
                "event": "research_failed",
                "data": {
                    "message": (
                        "An internal error occurred while executing the research."
                    ),
                },
            })

    async def event_stream():
        workflow_task = asyncio.create_task(execute_workflow())

        try:
            while True:
                event = await event_queue.get()

                event_name = event["event"]
                event_data = json.dumps(
                    event["data"],
                    ensure_ascii=False,
                )

                yield (
                    f"event: {event_name}\n"
                    f"data: {event_data}\n\n"
                )

                if event_name in {
                    "research_completed",
                    "research_failed",
                }:
                    break

        finally:
            if not workflow_task.done():
                workflow_task.cancel()

                with suppress(asyncio.CancelledError):
                    await workflow_task

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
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
