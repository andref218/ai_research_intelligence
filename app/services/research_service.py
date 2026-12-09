"""Application service responsible for executing research workflows."""

import asyncio

from app.orchestration.orchestrator import run_research as run_research_workflow


async def execute_research(
    objective: str,
    requested_formats: list[str],
    event_queue: asyncio.Queue | None = None,
) -> dict:
    result = await run_research_workflow(
        objective=objective,
        requested_formats=requested_formats,
        event_queue=event_queue,
    )

    return {
        "research_report": result["research_report"],
        "generated_files": result["generated_files"],
    }
