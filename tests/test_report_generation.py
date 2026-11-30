"""
Integration test for the report generation tools.

Tests Markdown formatting, report saving, PDF generation,
and PowerPoint presentation generation.
"""

from app.schemas.research_report import (
    ResearchReport,
    ReportFinding,
    StrategicRecommendation,
)
from app.tools.report.markdown_formatter import format_report_as_markdown
from app.tools.report.save_report import _save_report
from app.tools.report.generate_pdf import _generate_pdf
from app.tools.report.generate_presentation import _generate_presentation


report = ResearchReport(
    research_objective="Evaluate AI adoption opportunities among European SMEs.",
    executive_summary="AI adoption is creating opportunities for European SMEs.",
    market_analysis="European SMEs are increasingly exploring AI-powered solutions.",
    technology_analysis="LLMs and automation tools offer practical business applications.",
    competitive_analysis="Major technology providers are expanding their AI offerings.",
    key_findings=[
        ReportFinding(
            topic="Market adoption",
            finding="AI adoption is increasing among European SMEs.",
            verification_status="Partially verified",
            source_urls=["https://example.com/market"],
        ),
        ReportFinding(
            topic="Technology",
            finding="LLMs enable new business automation applications.",
            verification_status="Verified",
            source_urls=["https://example.com/technology"],
        ),
    ],
    strategic_recommendations=[
        StrategicRecommendation(
            recommendation="Evaluate AI automation opportunities.",
            rationale="Automation may improve operational efficiency.",
            expected_business_impact="Potential reduction in repetitive tasks.",
        ),
        StrategicRecommendation(
            recommendation="Develop an AI adoption strategy.",
            rationale="A structured strategy can guide implementation.",
            expected_business_impact="Better alignment between AI investments and business objectives.",
        ),
    ],
    sources=["https://example.com/market", "https://example.com/technology"],
    contradictions=["Some adoption estimates vary between sources."],
    limitations=["Limited availability of reliable SME-specific data."],
    overall_assessment="AI presents opportunities, but adoption decisions should be based on validated business needs.",
)

markdown = format_report_as_markdown(report)

print("Markdown generated successfully.")

print(_save_report(markdown, "integration_test_report"))
print(_generate_pdf(markdown, "integration_test_report"))
print(_generate_presentation(markdown, "integration_test_report"))

print("\nAll report generation tests completed.")
