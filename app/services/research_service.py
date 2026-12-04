"""Application service responsible for executing research workflows."""

from app.orchestration.orchestrator import run_research as run_research_workflow


async def execute_research(
    objective: str,
    requested_formats: list[str],
) -> dict:
    result = await run_research_workflow(
        objective=objective,
        requested_formats=requested_formats,
    )

    return {
        "research_report": result["research_report"],
        "generated_files": result["generated_files"],
    }