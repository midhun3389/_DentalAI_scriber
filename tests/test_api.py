"""
Automated unit tests for application API routes.

Validates correctness of endpoints like GET /health and POST /generate-note.
"""

from fastapi.testclient import TestClient


def test_health_check(test_client: TestClient) -> None:
    """
    Tests that the health check endpoint returns 200 OK and healthy status.
    """
    response = test_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_generate_note_success(test_client: TestClient) -> None:
    """
    Tests that generate-note returns 200 OK and placeholder message with valid input.
    """
    payload = {
        "transcript": "Patient has tooth sensitivity in number 3 molar. Suggested prophylaxis cleaning.",
        "metadata": {"patient_id": "P-456"},
    }
    response = test_client.post("/generate-note", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["message"] == "Pipeline not implemented yet"


def test_generate_note_validation_error(test_client: TestClient) -> None:
    """
    Tests that generate-note returns 422 Unprocessable Entity when transcript is too short.
    """
    payload = {
        "transcript": "Short",  # Minimum length in schema is 10 characters
    }
    response = test_client.post("/generate-note", json=payload)
    assert response.status_code == 422
