"""
Module containing API endpoints.

Defines the HTTP route handlers for health checks and note generation pipeline triggers.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from app.models.request import GenerateNoteRequest
from app.models.response import GenerateNoteResponse
from app.services.clinical_note_service import ClinicalNoteService
from app.utils.logger import logger

router = APIRouter()


def get_clinical_note_service() -> ClinicalNoteService:
    """
    Dependency injection provider for the ClinicalNoteService orchestrator.
    """
    return ClinicalNoteService()


@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Perform a system health check",
    response_description="A JSON containing application status.",
)
async def health_check() -> dict:
    """
    Checks the status of the service instance.
    """
    logger.info("Health check endpoint accessed.")
    return {"status": "healthy"}


@router.post(
    "/generate-note",
    response_model=GenerateNoteResponse,
    status_code=status.HTTP_200_OK,
    summary="Trigger the clinical note generation pipeline",
    response_description="The generated dental SOAP note output structure.",
)
async def generate_note(
    request: GenerateNoteRequest,
    service: ClinicalNoteService = Depends(get_clinical_note_service),
) -> GenerateNoteResponse:
    """
    Ingests a patient encounter transcript, processes it, and generates a SOAP note.
    """
    logger.info("Generate note endpoint accessed.")
    try:
        response = service.generate_note(request)
        
        # Explicitly return the exact payload required by the phase specification
        return GenerateNoteResponse(
            message="Pipeline not implemented yet"
        )
    except Exception as err:
        logger.exception("An error occurred during note generation processing: %s", err)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing the clinical note.",
        ) from err
