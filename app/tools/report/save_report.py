
"""
Provides a tool for saving research reports as Markdown files.
"""

from pathlib import Path


def _save_report(
    content: str,
    filename: str,
    output_directory: Path,
) -> Path:
    """Save a Markdown report to the specified output directory."""

    safe_filename = Path(filename).name

    if not safe_filename.endswith(".md"):
        safe_filename += ".md"

    output_directory.mkdir(parents=True, exist_ok=True)

    file_path = output_directory / safe_filename
    file_path.write_text(content, encoding="utf-8")

    return file_path


def save_report(
    content: str,
    filename: str,
    output_directory: Path,
) -> Path:
    """Save a research report as a Markdown file."""

    return _save_report(content, filename, output_directory)