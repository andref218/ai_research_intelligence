"""
Defines the structured output for the final research report.
"""

from pydantic import BaseModel, Field


class ReportFinding(BaseModel):
    topic: str
    finding: str
    verification_status: str
    source_urls: list[str] = Field(default_factory=list)


class StrategicRecommendation(BaseModel):
    recommendation: str
    rationale: str
    expected_business_impact: str


class ResearchReport(BaseModel):
    research_objective: str
    executive_summary: str

    market_analysis: str
    technology_analysis: str
    competitive_analysis: str

    key_findings: list[ReportFinding]
    strategic_recommendations: list[StrategicRecommendation]

    sources: list[str] = Field(default_factory=list)
    contradictions: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)

    overall_assessment: str
