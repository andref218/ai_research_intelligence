"""Tests for the FastAPI endpoints."""

from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.api.main import app


client = TestClient(app)


def test_health_check():
    
    """Verify that the health endpoint returns a successful response."""

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_create_research():

    """Verify that the research endpoint returns the expected results."""

    mock_result = {
        "research_report": {
            "title": "Test Research Report",
        },
        "generated_files": ["report.md"],
    }

    with patch(
        "app.api.routes.research.execute_research",
        new_callable=AsyncMock,
    ) as mock_execute:

        mock_execute.return_value = mock_result

        response = client.post(
            "/research",
            json={
                "objective": "Analyse the AI industry trends",
                "requested_formats": ["markdown"],
            },
        )

    assert response.status_code == 200
    assert response.json() == mock_result

    mock_execute.assert_awaited_once_with(
        objective="Analyse the AI industry trends",
        requested_formats=["markdown"],
    )

def test_create_research_invalid_request():

    """Verify that invalid research requests return HTTP 422."""

    response = client.post(
        "/research",
        json={
            "objective": "AI",
            "requested_formats": ["markdown"],
        },
    )

    assert response.status_code == 422

def test_create_research_internal_error():

    """Verify that unexpected service errors return HTTP 500."""

    with patch(
        "app.api.routes.research.execute_research",
        new_callable=AsyncMock,
    ) as mock_execute:

        mock_execute.side_effect = Exception("Internal test error")

        response = client.post(
            "/research",
            json={
                "objective": "Analyse the AI industry trends",
                "requested_formats": ["markdown"],
            },
        )

    assert response.status_code == 500
    assert response.json() == {
        "detail": "An internal error occurred while executing the research."
    }