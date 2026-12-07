
"""Temporary storage management for generated research reports."""

import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4


TEMP_REPORTS_DIR = (Path("reports") / "temporary").resolve()
RETENTION_PERIOD = timedelta(minutes=30)


def create_run_directory() -> tuple[str, Path]:
    """Create a unique directory for a research execution."""

    TEMP_REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    cleanup_expired_runs()

    run_id = uuid4().hex
    run_directory = TEMP_REPORTS_DIR / run_id

    run_directory.mkdir(parents=True, exist_ok=False)

    return run_id, run_directory


def cleanup_expired_runs() -> None:
    """Remove research directories that have exceeded the retention period."""

    if not TEMP_REPORTS_DIR.exists():
        return

    now = datetime.now(timezone.utc)

    for run_directory in TEMP_REPORTS_DIR.iterdir():
        if not run_directory.is_dir():
            continue

        modified_at = datetime.fromtimestamp(
            run_directory.stat().st_mtime,
            tz=timezone.utc,
        )

        if now - modified_at > RETENTION_PERIOD:
            shutil.rmtree(run_directory)
