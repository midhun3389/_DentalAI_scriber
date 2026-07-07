"""
Module containing the main clinical note generation orchestrator service.

Defines the core pipeline workflow, calling individual sub-services in order
(Validation, Preprocessing, Knowledge base retrieval, Prompt construction,
LLM generation, and Judge evaluation) to deliver a finalized clinical SOAP note.
"""

from app.models.request import GenerateNoteRequest
from app.models.response import GenerateNoteResponse
from app.services.validation import ValidationService
from app.services.preprocessing import PreprocessingService
from app.services.knowledge import KnowledgeService
from app.utils.logger import logger


class ClinicalNoteService:
    """
    Orchestrates the entire generation pipeline.

    Coordinates input validation and passes workflow steps sequentially.
    """

    def __init__(self) -> None:
        """
        Initializes the orchestrator service and its dependencies.
        """
        self.validation_service = ValidationService()
        self.preprocessing_service = PreprocessingService()
        self.knowledge_service = KnowledgeService()
        
        # TODO: Instantiate the following services in future phases:
        # - PromptBuilderService (Phase 4)
        # - LLMService (Phase 4)
        # - JudgeService (Phase 5)
        
        logger.debug("ClinicalNoteService orchestrator initialized.")

    def generate_note(self, request: GenerateNoteRequest) -> GenerateNoteResponse:
        """
        Orchestrates the workflow steps to generate a dental clinical note.

        Args:
            request: The GenerateNoteRequest containing input transcript and metadata.

        Returns:
            GenerateNoteResponse containing execution status.
        """
        logger.info("Starting clinical note generation pipeline...")

        # Step 1: Validate input transcript
        validation_result = self.validation_service.validate_transcript(request.transcript)
        if not validation_result.is_valid:
            logger.warning("Input transcript validation failed.")
            return GenerateNoteResponse(
                success=False,
                message="Validation failed.",
                errors=validation_result.errors,
            )

        logger.info("Clinical note generation pipeline: Validation passed.")

        # Step 2: Preprocess transcript
        cleaned_transcript = self.preprocessing_service.clean_transcript(request.transcript)

        # Step 3: Load domain knowledge context
        knowledge_context = self.knowledge_service.load_knowledge()
        logger.info("Knowledge context has been loaded.")

        return GenerateNoteResponse(
            success=True,
            message="Validation passed. Remaining pipeline is not implemented yet."
        )

