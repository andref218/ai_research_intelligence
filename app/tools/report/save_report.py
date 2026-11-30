"""
Provides a tool for saving research reports as Markdown files.
"""

from pathlib import Path

from agents import function_tool


REPORTS_DIR = Path("reports")


def _save_report(content: str, filename: str) -> str:
    """Save a Markdown report to the reports directory."""

    safe_filename = Path(filename).name

    if not safe_filename.endswith(".md"):
        safe_filename += ".md"

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    file_path = REPORTS_DIR / safe_filename
    file_path.write_text(content, encoding="utf-8")

    return f"Report successfully saved to {file_path}"


@function_tool
def save_report(content: str, filename: str) -> str:
    """Save a research report as a Markdown file."""

    return _save_report(content, filename)
