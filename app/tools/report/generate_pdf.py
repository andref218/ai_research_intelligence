"""
Provides a tool for generating research reports as PDF files.
"""

from pathlib import Path
import re
from html import escape

from agents import function_tool

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    ListFlowable,
    ListItem,
)


def _format_inline(text: str) -> str:
    """Convert basic Markdown inline formatting to ReportLab markup."""

    parts = re.split(r"(\*\*.*?\*\*)", text)
    formatted_parts = []

    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            formatted_parts.append(f"<b>{escape(part[2:-2])}</b>")
        else:
            formatted_parts.append(escape(part))

    return "".join(formatted_parts)


def _generate_pdf(content: str, filename: str) -> str:
    """Generate a PDF report from Markdown content."""

    safe_filename = Path(filename).name

    if not safe_filename.endswith(".pdf"):
        safe_filename += ".pdf"

    reports_dir = Path("reports")
    reports_dir.mkdir(parents=True, exist_ok=True)

    file_path = reports_dir / safe_filename

    document = SimpleDocTemplate(
        str(file_path),
        pagesize=A4,
    )

    styles = getSampleStyleSheet()

    story = []
    bullet_items = []

    def add_bullet_list():
        if bullet_items:
            items = [
                ListItem(Paragraph(item, styles["BodyText"]))
                for item in bullet_items
            ]

            story.append(
                ListFlowable(
                    items,
                    bulletType="bullet",
                    leftIndent=20,
                )
            )

            story.append(Spacer(1, 8))
            bullet_items.clear()

    for line in content.splitlines():

        line = line.strip()

        if not line:
            add_bullet_list()
            story.append(Spacer(1, 8))
            continue

        if line.startswith("# "):
            add_bullet_list()
            story.append(
                Paragraph(_format_inline(line[2:]), styles["Title"])
            )
            story.append(Spacer(1, 12))

        elif line.startswith("## "):
            add_bullet_list()
            story.append(
                Paragraph(_format_inline(line[3:]), styles["Heading1"])
            )
            story.append(Spacer(1, 8))

        elif line.startswith("### "):
            add_bullet_list()
            story.append(
                Paragraph(_format_inline(line[4:]), styles["Heading2"])
            )
            story.append(Spacer(1, 6))

        elif line.startswith("- ") or line.startswith("* "):
            bullet_items.append(_format_inline(line[2:]))

        else:
            add_bullet_list()
            story.append(
                Paragraph(_format_inline(line), styles["BodyText"])
            )
            story.append(Spacer(1, 6))

    add_bullet_list()

    document.build(story)

    return f"PDF successfully generated at {file_path}"


@function_tool
def generate_pdf(content: str, filename: str) -> str:
    """Generate a research report as a PDF file from Markdown content."""

    return _generate_pdf(content, filename)
