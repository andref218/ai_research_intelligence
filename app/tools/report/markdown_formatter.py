"""
Formats a structured research report as Markdown.
"""

from app.schemas.research_report import ResearchReport


def format_report_as_markdown(report: ResearchReport) -> str:
    """
    Converts a ResearchReport object into a formatted Markdown document.
    """

    sections = [
        "# Business Research Report",
        "",
        f"**Research Objective:** {report.research_objective}",
        "",
        "## Executive Summary",
        "",
        report.executive_summary,
        "",
        "## Market Analysis",
        "",
        report.market_analysis,
        "",
        "## Technology Analysis",
        "",
        report.technology_analysis,
        "",
        "## Competitive Analysis",
        "",
        report.competitive_analysis,
        "",
        "## Key Findings",
        "",
    ]

    for finding in report.key_findings:
        sections.extend([
            f"### {finding.topic}",
            "",
            finding.finding,
            "",
            f"**Verification Status:** {finding.verification_status}",
            "",
        ])

        if finding.source_urls:
            sections.append("**Sources:**")
            sections.extend(
                f"- {url}" for url in finding.source_urls
            )
            sections.append("")

    sections.extend([
        "## Strategic Recommendations",
        "",
    ])

    for index, recommendation in enumerate(
        report.strategic_recommendations,
        start=1,
    ):
        sections.extend([
            f"### {index}. {recommendation.recommendation}",
            "",
            f"**Rationale:** {recommendation.rationale}",
            "",
            f"**Expected Business Impact:** "
            f"{recommendation.expected_business_impact}",
            "",
        ])

    sections.extend([
        "## Sources",
        "",
    ])

    if report.sources:
        sections.extend(f"- {source}" for source in report.sources)
    else:
        sections.append("No sources provided.")

    sections.extend([
        "",
        "## Contradictions",
        "",
    ])

    if report.contradictions:
        sections.extend(
            f"- {contradiction}"
            for contradiction in report.contradictions
        )
    else:
        sections.append("No contradictions identified.")

    sections.extend([
        "",
        "## Limitations",
        "",
    ])

    if report.limitations:
        sections.extend(
            f"- {limitation}"
            for limitation in report.limitations
        )
    else:
        sections.append("No limitations provided.")

    sections.extend([
        "",
        "## Overall Assessment",
        "",
        report.overall_assessment,
        "",
    ])

    return "\n".join(sections)
