
"""Main entry point for the FastAPI application."""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.health import router as health_router
from app.api.routes.research import router as research_router
from app.tools.report.temporary_storage import cleanup_expired_runs

# Periodically removes expired research report directories.
async def cleanup_scheduler():
    """Periodically remove expired research report directories."""

    while True:
        await asyncio.sleep(60)

        await asyncio.to_thread(cleanup_expired_runs)

# Manages the cleanup task during application startup and shutdown.
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown tasks."""

    # Clean expired reports when the application starts.
    await asyncio.to_thread(cleanup_expired_runs)

    # Start the periodic cleanup task.
    cleanup_task = asyncio.create_task(cleanup_scheduler())

    try:
        yield

    finally:
        # Stop the cleanup task when the application shuts down.
        cleanup_task.cancel()

        try:
            await cleanup_task
        except asyncio.CancelledError:
            pass


app = FastAPI(
    title="AI Research Intelligence API",
    description="API for the AI Research Intelligence Platform.",
    version="0.1.0",
    lifespan=lifespan,
)

# Enable CORS to allow the React frontend to communicate with the FastAPI backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(research_router)
