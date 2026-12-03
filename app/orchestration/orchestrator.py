"""
Orchestrates the complete AI Research Intelligence workflow.
Coordinates research agents, verification, and report generation.
"""

import json
from datetime import datetime, timezone
from uuid import uuid4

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


async def run_research(objective: str, requested_formats: list[str]):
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

        print("\n[1/6] Starting Research Planner Agent...", flush=True)

        # Generate the research plan based on the user's objective.
        result = await Runner.run(
            research_planner_agent,
            objective
        )

        research_plan = result.final_output

        # Capture token usage for all model calls made during the Research Planner execution.
        research_planner_usage = result.context_wrapper.usage

        # 3. Execute the specialized research agents.
        # Keep Tavily connected throughout research and verification.
        async with tavily_mcp_server:

            print("\n[2/6] Starting Market Research Agent...", flush=True)
            
            # Market Research Agent: investigates the market.
            market_result = await Runner.run(
                market_research_agent,
                research_plan.market_research_task,
                max_turns=4,
            )

            # Capture token usage for all model calls made during the Market Research execution.
            market_research_usage = market_result.context_wrapper.usage

            async with huggingface_mcp_server:

                print("\n[3/6] Starting Technology Research Agent...", flush=True)

                # Technology Research Agent: investigates relevant technologies.
                technology_result = await Runner.run(
                    technology_research_agent,
                    research_plan.technology_research_task,
                    max_turns=8,
                )

                # Capture token usage for all model calls made during the Technology Research execution.
                technology_research_usage = technology_result.context_wrapper.usage

            print("\n[4/6] Starting Competitor Research Agent...", flush=True)

            # Competitor Research Agent: investigates market competitors.
            competitor_result = await Runner.run(
                competitor_research_agent,
                research_plan.competitor_research_task,
                max_turns=8,
            )

            # Capture token usage for all model calls made during the Competitor Research execution.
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

            print("\n[5/6] Starting Verification & Analysis Agent...", flush=True)

            # Verification & Analysis Agent: verifies claims,
            # assesses sources and identifies research gaps.
            verification_result = await Runner.run(
                verification_analysis_agent,
                verification_input,
                max_turns=8,
            )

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

        print("\n[6/6] Starting Report Writer Agent...", flush=True)

        # Generate the final structured research report.
        report_result = await Runner.run(
            report_writer_agent,
            report_writer_input,
            max_turns=4,
        )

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

        print("\nResearch workflow completed successfully!", flush=True)

        # 6. Convert the structured report into Markdown.
        markdown_content = format_report_as_markdown(
            report_result.final_output
        )

        # 7. Generate a unique filename for this research execution.
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        run_id = uuid4().hex[:8]
        filename = f"research_report_{timestamp}_{run_id}"

        print("\nGenerating requested report formats...", flush=True)

        # Generate only the report formats requested by the user.
        generated_files = []

        if "markdown" in requested_formats:
            generated_files.append(
                save_report(markdown_content, filename)
            )

        if "pdf" in requested_formats:
            generated_files.append(
                generate_pdf(markdown_content, filename)
            )

        if "pptx" in requested_formats:
            generated_files.append(
                generate_presentation(markdown_content, filename)
            )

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