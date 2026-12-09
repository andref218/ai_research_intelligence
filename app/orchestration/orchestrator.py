"""
Orchestrates the complete AI Research Intelligence workflow.
Coordinates research agents, verification, and report generation.
"""

import asyncio
import json
import time

from datetime import datetime, timezone

from typing import Any

from agents import Runner, trace

from app.agents.research_planner import research_planner_agent
from app.agents.market_researcher import market_research_agent
from app.agents.technology_researcher import technology_research_agent
from app.agents.competitor_researcher import competitor_research_agent
from app.agents.verification_analyst import verification_analysis_agent
from app.agents.report_writer import report_writer_agent

from app.tools.mcp.tavily import tavily_mcp_server
from app.tools.mcp.huggingface import huggingface_mcp_server

from app.tools.report.markdown_formatter import format_report_as_markdown
from app.tools.report.save_report import save_report
from app.tools.report.generate_pdf import generate_pdf
from app.tools.report.generate_presentation import generate_presentation

from app.tools.report.temporary_storage import create_run_directory


async def run_agent_with_events(
    agent_name: str,
    agent: Any,
    agent_input: str,
    event_queue: asyncio.Queue | None = None,
    max_turns: int | None = None,
):
    """Execute an agent and emit lifecycle events."""

    if event_queue is not None:
        event_queue.put_nowait({
            "event": "agent_started",
            "data": {
                "agent": agent_name,
                "status": "running",
            },
        })

    try:
        if max_turns is None:
            result = await Runner.run(
                agent,
                agent_input,
            )
        else:
            result = await Runner.run(
                agent,
                agent_input,
                max_turns=max_turns,
            )
    except asyncio.CancelledError:
        if event_queue is not None:
            event_queue.put_nowait({
                "event": "agent_cancelled",
                "data": {
                    "agent": agent_name,
                    "status": "cancelled",
                },
            })

        raise

    except Exception:
        if event_queue is not None:
            event_queue.put_nowait({
                "event": "agent_failed",
                "data": {
                    "agent": agent_name,
                    "status": "failed",
                },
            })

        raise

    if event_queue is not None:
        event_queue.put_nowait({
            "event": "agent_completed",
            "data": {
                "agent": agent_name,
                "status": "completed",
            },
        })

    return result

async def run_research(
    objective: str,
    requested_formats: list[str],
    event_queue: asyncio.Queue | None = None,
):
    """Execute the research workflow."""

    # 1. Validate the requested report formats.
    allowed_formats = {"markdown", "pdf", "pptx"}

    invalid_formats = set(requested_formats) - allowed_formats

    if invalid_formats:
        raise ValueError(
            f"Unsupported report formats: {invalid_formats}"
        )

    # 2. Start tracing and execute the research workflow.
    with trace("AI Research Intelligence - Research Workflow"):

        print("\n[1/5] Starting Research Planner Agent...", flush=True)

        # Generate the research plan based on the user's objective.
        try:
            result = await run_agent_with_events(
                agent_name="Research Planner",
                agent=research_planner_agent,
                agent_input=objective,
                event_queue=event_queue,
            )
        except Exception as error:
            print(
                f"\n[ERROR] Research Planner Agent failed: {error}",
                flush=True,
            )
            raise

        research_plan = result.final_output

        # Capture token usage for all model calls made during the Research Planner execution.
        research_planner_usage = result.context_wrapper.usage

        # 3. Execute the specialized research agents concurrently.
        # Keep Tavily connected throughout research and verification.
        # Hugging Face is only needed during Technology Research.
        async with tavily_mcp_server:
            async with huggingface_mcp_server:

                print("\n[2/5] Starting Market, Technology and Competitor Research Agents concurrently...", flush=True)

                research_start_time = time.perf_counter()

                try:
                    async with asyncio.TaskGroup() as task_group:
                        market_task = task_group.create_task(
                            run_agent_with_events(
                                agent_name="Market Research",
                                agent=market_research_agent,
                                agent_input=research_plan.market_research_task,
                                event_queue=event_queue,
                                max_turns=6,
                            )
                        )

                        technology_task = task_group.create_task(
                            run_agent_with_events(
                                agent_name="Technology Research",
                                agent=technology_research_agent,
                                agent_input=research_plan.technology_research_task,
                                event_queue=event_queue,
                                max_turns=8,
                            )
                        )

                        competitor_task = task_group.create_task(
                            run_agent_with_events(
                                agent_name="Competitor Research",
                                agent=competitor_research_agent,
                                agent_input=research_plan.competitor_research_task,
                                event_queue=event_queue,
                                max_turns=8,
                            )
                        )

                    market_result = market_task.result()
                    technology_result = technology_task.result()
                    competitor_result = competitor_task.result()

                except Exception as error:
                    print(
                        f"\n[ERROR] Research agents execution failed: {error}",
                        flush=True,
                    )
                    raise

                research_duration = time.perf_counter() - research_start_time

                print(
                    f"\nResearch agents completed in {research_duration:.2f} seconds.",
                    flush=True,
                )

                # Capture token usage for each research agent.
                market_research_usage = market_result.context_wrapper.usage
                technology_research_usage = technology_result.context_wrapper.usage
                competitor_research_usage = competitor_result.context_wrapper.usage

            # 4. Aggregate the research findings into a JSON string for verification.
            verification_input = json.dumps(
                {
                    "research_objective": objective,
                    "market_findings": market_result.final_output.model_dump(),
                    "technology_findings": technology_result.final_output.model_dump(),
                    "competitor_findings": competitor_result.final_output.model_dump(),
                },
                indent=4,
                ensure_ascii=False,
            )

            print("\n[3/5] Starting Verification & Analysis Agent...", flush=True)

            # Verification & Analysis Agent: verifies claims,
            # assesses sources and identifies research gaps.
            try:
                verification_result = await run_agent_with_events(
                    agent_name="Verification & Analysis",
                    agent=verification_analysis_agent,
                    agent_input=verification_input,
                    event_queue=event_queue,
                    max_turns=8,
            )
            except Exception as error:
                print(
                    f"\n[ERROR] Verification & Analysis Agent failed: {error}",
                    flush=True,
                )
                raise

            # Capture token usage for all model calls made during the Verification & Analysis execution.
            verification_analysis_usage = verification_result.context_wrapper.usage

        # 5. Aggregate the research findings and verification results into a JSON string for report writing.
        report_writer_input = json.dumps(
            {
                "research_objective": objective,
                "market_findings": market_result.final_output.model_dump(),
                "technology_findings": technology_result.final_output.model_dump(),
                "competitor_findings": competitor_result.final_output.model_dump(),
                "verification_analysis": verification_result.final_output.model_dump(),
            },
            indent=4,
            ensure_ascii=False,
        )

        print("\n[4/5] Starting Report Writer Agent...", flush=True)

        # Generate the final structured research report.
        try:
            report_result = await run_agent_with_events(
                agent_name="Report Writer",
                agent=report_writer_agent,
                agent_input=report_writer_input,
                event_queue=event_queue,
                max_turns=4,
            )
        except Exception as error:
            print(
                f"\n[ERROR] Report Writer Agent failed: {error}",
                flush=True,
            )
            raise

        # Capture token usage for all model calls made during the Report Writer execution.
        report_writer_usage = report_result.context_wrapper.usage

        # Collect token usage from all agents for workflow-level aggregation.
        agent_usages = {
            "Research Planner": research_planner_usage,
            "Market Research": market_research_usage,
            "Technology Research": technology_research_usage,
            "Competitor Research": competitor_research_usage,
            "Verification & Analysis": verification_analysis_usage,
            "Report Writer": report_writer_usage,
        }

        # Calculate the total token usage across all agents.
        total_input_tokens = sum(
            usage.input_tokens for usage in agent_usages.values()
        )

        total_output_tokens = sum(
            usage.output_tokens for usage in agent_usages.values()
        )

        total_tokens = sum(
            usage.total_tokens for usage in agent_usages.values()
        )

        total_model_requests = sum(
            usage.requests for usage in agent_usages.values()
        )

        # Build a detailed token usage summary for each agent.
        agent_usage_summary = {
            agent_name: {
                "input_tokens": usage.input_tokens,
                "output_tokens": usage.output_tokens,
                "total_tokens": usage.total_tokens,
                "requests": usage.requests,
            }
            for agent_name, usage in agent_usages.items()
        }

        # 6. Convert the structured report into Markdown.
        try:
            markdown_content = format_report_as_markdown(
                report_result.final_output
            )
        except Exception as error:
            print(
                f"\n[ERROR] Markdown formatting failed: {error}",
                flush=True,
            )
            raise

        # 7. Create a temporary directory for this research execution.
        run_id, output_directory = create_run_directory()

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = f"research_report_{timestamp}"

        print("\n[5/5] Generating requested report formats...", flush=True)

        # Generate only the report formats requested by the user.
        generated_files = []

        if "markdown" in requested_formats:
            try:
                file_path = save_report(
                    markdown_content,
                    filename,
                    output_directory,
                )

                generated_files.append({
                    "format": "markdown",
                    "filename": file_path.name,
                    "download_url": f"/research/download/{run_id}/markdown",
                })

            except Exception as error:
                print(
                    f"\n[ERROR] Markdown report generation failed: {error}",
                    flush=True,
                )
                raise

        if "pdf" in requested_formats:
            try:
                file_path = generate_pdf(
                    markdown_content,
                    filename,
                    output_directory,
                )

                generated_files.append({
                    "format": "pdf",
                    "filename": file_path.name,
                    "download_url": f"/research/download/{run_id}/pdf",
                })

            except Exception as error:
                print(
                    f"\n[ERROR] PDF report generation failed: {error}",
                    flush=True,
                )
                raise

        if "pptx" in requested_formats:
            try:
                file_path = generate_presentation(
                    markdown_content,
                    filename,
                    output_directory,
                )

                generated_files.append({
                    "format": "pptx",
                    "filename": file_path.name,
                    "download_url": f"/research/download/{run_id}/pptx",
                })

            except Exception as error:
                print(
                    f"\n[ERROR] PowerPoint report generation failed: {error}",
                    flush=True,
                )
                raise

        print("\nResearch workflow completed successfully!", flush=True)

        # 8. Return the final report, generated files, and token usage summary.
        return {
            "research_report": report_result.final_output.model_dump(),
            "generated_files": generated_files,
            "token_usage": {
                "agents": agent_usage_summary,
                "total": {
                    "input_tokens": total_input_tokens,
                    "output_tokens": total_output_tokens,
                    "total_tokens": total_tokens,
                    "requests": total_model_requests,
                },
            },
        }