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
from app.services.prompt_builder import PromptBuilderService
from app.services.llm_service import LLMService
from app.services.judge import JudgeService
from app.utils.logger import logger


class ClinicalNoteService:
    """
    Orchestrates the entire generation pipeline.
    
    Coordinates input validation, cleaning, prompt formatting, LLM completion,
    and output evaluation into a single transactional service interface.
    """

    def __init__(self) -> None:
        """
        Initializes the orchestrator service and its dependencies.
        """
        self.validation_service = ValidationService()
        self.preprocessing_service = PreprocessingService()
        self.knowledge_service = KnowledgeService()
        self.prompt_builder_service = PromptBuilderService()
        self.llm_service = LLMService()
        self.judge_service = JudgeService()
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
        validation_result = self.validation_service.validate(request.transcript)
        if not validation_result.is_valid:
            logger.warning("Input transcript validation failed.")
            return GenerateNoteResponse(
                message="Validation failed: Transcript does not meet rule requirements.",
                errors=validation_result.errors,
            )

        logger.info("Clinical note generation pipeline: Validation passed.")
        return GenerateNoteResponse(
            message="Validation passed. Remaining pipeline is not implemented yet."
        )
