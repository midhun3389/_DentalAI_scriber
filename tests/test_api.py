"""
Automated unit and integration tests for application API routes and services.

Validates correctness of endpoints like GET /health and POST /generate-note,
and runs rule-based validations for the ValidationService.
"""

from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from app.models.llm import LLMResponse
from app.services.validation import ValidationService


# ==========================================
# API Endpoint Integration Tests
# ==========================================

def test_health_check(test_client: TestClient) -> None:
    """
    Tests that the health check endpoint returns 200 OK and healthy status.
    """
    response = test_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


@patch("app.services.clinical_note_service.LLMService.generate")
def test_generate_note_success(mock_generate: MagicMock, test_client: TestClient) -> None:
    """
    Tests that generate-note returns 200 OK and clinical note content with valid input.
    """
    mock_generate.return_value = LLMResponse(
        success=True,
        raw_response="Mocked generated clinical SOAP note.",
        model="grok-beta"
    )

    payload = {
        "transcript": "Patient has tooth sensitivity in number 3 molar. Suggested prophylaxis cleaning.",
        "metadata": {"patient_id": "P-456"},
    }
    response = test_client.post("/generate-note", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Mocked generated clinical SOAP note."
    assert data["errors"] is None


def test_generate_note_failed_validation(test_client: TestClient) -> None:
    """
    Tests that generate-note returns 200 OK with validation errors in response body
    when transcript passes Pydantic checks but fails ValidationService rules.
    """
    payload = {
        "transcript": "Short transcript but passes Pydantic.",  # Length 38, but has no dental terms
    }
    response = test_client.post("/generate-note", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is False
    assert data["message"] == "Validation failed."
    assert "Transcript does not appear to be dental-related." in data["errors"]


def test_generate_note_pydantic_error(test_client: TestClient) -> None:
    """
    Tests that generate-note returns 422 Unprocessable Entity when transcript fails Pydantic schema rules.
    """
    payload = {
        "transcript": "Short",  # Minimum length in schema is 10 characters
    }
    response = test_client.post("/generate-note", json=payload)
    assert response.status_code == 422


# ==========================================
# ValidationService Unit Tests
# ==========================================

def test_validation_empty_transcript() -> None:
    """
    Tests that empty or whitespace-only transcripts fail validation.
    """
    service = ValidationService()
    
    res1 = service.validate_transcript("")
    assert not res1.is_valid
    assert "Transcript must not be empty." in res1.errors

    res2 = service.validate_transcript("      ")
    assert not res2.is_valid
    assert "Transcript must not be empty." in res2.errors


def test_validation_short_transcript() -> None:
    """
    Tests that transcripts with fewer than 20 characters fail validation.
    """
    service = ValidationService()
    
    # 11 characters (has dental term)
    res = service.validate_transcript("Tooth pain.")
    assert not res.is_valid
    assert "Transcript must contain at least 20 characters." in res.errors


def test_validation_very_long_transcript() -> None:
    """
    Tests that transcripts exceeding 10,000 characters fail validation.
    """
    service = ValidationService()
    
    long_text = "tooth " * 2000  # 12,000 characters
    res = service.validate_transcript(long_text)
    assert not res.is_valid
    assert "Transcript must not exceed 10,000 characters." in res.errors


def test_validation_non_dental_transcript() -> None:
    """
    Tests that transcripts lacking dental-related keywords fail validation.
    """
    service = ValidationService()
    
    text = "This is a random text about building software and writing unit tests in python."
    res = service.validate_transcript(text)
    assert not res.is_valid
    assert "Transcript does not appear to be dental-related." in res.errors


def test_validation_valid_dental_transcript() -> None:
    """
    Tests that a valid dental transcript passes all validation rules.
    """
    service = ValidationService()
    
    text = "Patient reports severe pain in the left molar tooth."
    res = service.validate_transcript(text)
    assert res.is_valid
    assert len(res.errors) == 0
    assert "ASR confidence-score validation is not yet implemented." in res.warnings
