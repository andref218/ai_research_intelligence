"""
Manually executes the complete AI Research Intelligence workflow.
Used for development and testing purposes.
"""

import asyncio
import json

from app.orchestration.orchestrator import run_research


async def main():
    objective = """
    Analyze the European market for AI solutions targeting SMEs.
    Identify market opportunities, emerging technologies and the main competitors.
    """

    requested_formats = [
        "markdown",
        "pdf",
        "pptx",
    ]

    result = await run_research(
        objective=objective,
        requested_formats=requested_formats,
    )

    print("\nRESEARCH REPORT:")
    print(json.dumps(
        result["research_report"],
        indent=4,
        ensure_ascii=False,
    ))

    print("\nGENERATED FILES:")
    for file in result["generated_files"]:
        print(f"- {file}")

    # Display token usage summary.
    token_usage = result["token_usage"]

    print("\n" + "=" * 50)
    print("TOKEN USAGE SUMMARY")
    print("=" * 50)

    # Display token usage for each agent.
    for agent_name, usage in token_usage["agents"].items():
        print(f"\n{agent_name.upper()}")
        print(f"Input tokens:       {usage['input_tokens']:,}")
        print(f"Output tokens:      {usage['output_tokens']:,}")
        print(f"Total tokens:       {usage['total_tokens']:,}")
        print(f"Model requests:     {usage['requests']}")

    # Display total token usage across the workflow.
    total_usage = token_usage["total"]

    print("\n" + "=" * 50)
    print("WORKFLOW TOTAL")
    print("=" * 50)
    print(f"Input tokens:       {total_usage['input_tokens']:,}")
    print(f"Output tokens:      {total_usage['output_tokens']:,}")
    print(f"Total tokens:       {total_usage['total_tokens']:,}")
    print(f"Model requests:     {total_usage['requests']}")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())