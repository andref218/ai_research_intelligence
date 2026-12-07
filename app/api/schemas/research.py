"""Request and response schemas for the research endpoint."""

from pydantic import BaseModel, Field

from typing import Literal, Any

class ResearchRequest(BaseModel):
    objective: str = Field(
        min_length=10,
        description="The research objective to investigate.",
    )

    requested_formats: list[Literal["markdown", "pdf", "pptx"]] = Field(
        default_factory=lambda: ["markdown"],
        description="The requested report formats.",
)
    
class GeneratedFile(BaseModel):
    format: Literal["markdown", "pdf", "pptx"]
    filename: str
    download_url: str

class ResearchResponse(BaseModel):
    research_report: dict[str, Any]
    generated_files: list[GeneratedFile]