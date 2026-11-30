
"""
Manually executes the Report Writer Agent.
Used for development and testing purposes.
"""

import asyncio
import json

from agents import Runner

from app.agents.report_writer import report_writer_agent


async def main():

    research_input = """
    Research objective:
    Assess the adoption of AI technologies among European SMEs.

    Market Research Findings:
    - AI adoption among European enterprises is increasing.
    - Smaller businesses face financial and technical barriers.
    - Access to skilled employees remains a significant challenge.

    Technology Research Findings:
    - RAG is an established implementation pattern for enterprise AI.
    - AI agents are becoming increasingly relevant for business automation.
    - Smaller open-weight models offer additional deployment options.

    Competitor Research Findings:
    - Microsoft, AWS and Google Cloud offer enterprise AI platforms.
    - OpenAI and IBM provide AI solutions for enterprise customers.
    - Salesforce and ServiceNow integrate AI into business workflows.

    Verification & Analysis Results:

    Overall assessment:
    The research has low to moderate reliability.

    Verified claims:
    - AI adoption among European enterprises has increased,
      although current SME adoption rates remain uncertain.
    - Financial constraints and skills shortages are
      partially supported by available evidence.

    Partially verified claims:
    - Smaller firms adopt AI more slowly than larger firms.
    - Enterprise AI platforms are offered by the identified vendors.

    Unverified claims:
    - RAG is an established implementation pattern across enterprises.
    - AI agents are becoming increasingly relevant for business automation.
    - Smaller open-weight models provide more cost-effective deployment options.

    Research gaps:
    - Current AI adoption rates among European SMEs.
    - SME-specific adoption of RAG and AI agents.
    - Cost and accessibility of enterprise AI solutions for SMEs.

    Contradictions:
    - AI adoption is increasing while smaller businesses continue
      to face significant adoption barriers.

    Limitations:
    - Some sources contain historical data.
    - Micro-enterprises with fewer than 10 employees
      are not fully represented.
    - Several technology and competitor claims lack direct evidence.

    Your task:
    Produce a comprehensive business research report.

    Preserve the verification status of every relevant claim.
    Do not present unverified claims as established facts.
    """

    result = await Runner.run(
        report_writer_agent,
        research_input,
        max_turns=5,
    )

    print(
        json.dumps(
            result.final_output.model_dump(),
            indent=4,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    asyncio.run(main())
