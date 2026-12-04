"""Main entry point for the FastAPI application."""

from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.research import router as research_router

app = FastAPI(
    title="AI Research Intelligence API",
    description="API for the AI Research Intelligence Platform.",
    version="0.1.0",
)

app.include_router(health_router)
app.include_router(research_router)