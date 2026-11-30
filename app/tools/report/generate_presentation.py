
"""
Provides a tool for generating executive PowerPoint presentations.
"""

from pathlib import Path

from agents import function_tool
from pptx import Presentation
from pptx.util import Inches, Pt


def _generate_presentation(content: str, filename: str) -> str:
    """Generate an executive PowerPoint presentation from Markdown."""

    safe_filename = Path(filename).name

    if not safe_filename.endswith(".pptx"):
        safe_filename += ".pptx"

    reports_dir = Path("reports")
    reports_dir.mkdir(parents=True, exist_ok=True)

    file_path = reports_dir / safe_filename

    sections = {}
    current_section = None

    for line in content.splitlines():
        line = line.strip()

        if line.startswith("## "):
            current_section = line[3:].strip()
            sections[current_section] = []

        elif current_section and line:
            sections[current_section].append(line)

    presentation = Presentation()

    def add_slide(title: str, content_lines: list[str]):
        slide = presentation.slides.add_slide(
            presentation.slide_layouts[1]
        )

        slide.shapes.title.text = title

        text_frame = slide.placeholders[1].text_frame
        text_frame.clear()

        for line in content_lines:
            line = line.strip()

            # Remove Markdown heading markers and bold formatting.
            line = line.lstrip("#").strip()
            line = line.replace("**", "")

            if line.startswith("- "):
                paragraph = text_frame.add_paragraph()
                paragraph.text = line[2:]
                paragraph.level = 0
            else:
                paragraph = text_frame.add_paragraph()
                paragraph.text = line

            paragraph.font.size = Pt(18)

    add_slide(
        "Executive Summary",
        sections.get("Executive Summary", []),
    )

    key_findings = (
        sections.get("Key Findings", [])
        or sections.get("Findings", [])
    )

    add_slide(
        "Key Findings",
        key_findings[:5],
    )

    recommendations = (
        sections.get("Strategic Recommendations", [])
        or sections.get("Recommendations", [])
    )

    add_slide(
        "Strategic Recommendations",
        recommendations[:4],
    )

    presentation.save(file_path)

    return f"Presentation successfully generated at {file_path}"


@function_tool
def generate_presentation(content: str, filename: str) -> str:
    """Generate an executive PowerPoint presentation from a research report."""

    return _generate_presentation(content, filename)
