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
            GenerateNoteResponse containing execution status and generated SOAP note sections.
        """
        logger.info("Starting clinical note generation pipeline...")

        # Step 1: Validate input transcript
        if not self.validation_service.validate(request):
            logger.warning("Input transcript validation failed.")
            return GenerateNoteResponse(
                message="Validation failed: Invalid or incomplete transcript format."
            )

        # Step 2: Preprocess text
        cleaned_transcript = self.preprocessing_service.clean_transcript(request.transcript)

        # Step 3: Load dental knowledge context
        abbreviations = self.knowledge_service.get_abbreviations()
        terminology = self.knowledge_service.get_terminology()
        tooth_numbering = self.knowledge_service.get_tooth_numbering()
        soap_template = self.knowledge_service.get_soap_template()
        
        context = {
            "abbreviations": abbreviations,
            "terminology": terminology,
            "tooth_numbering": tooth_numbering,
            "soap_template": soap_template,
        }

        # Step 4: Construct LLM prompts
        prompts = self.prompt_builder_service.build_prompts(cleaned_transcript, context)

        # Step 5: Execute LLM generation
        raw_sections = self.llm_service.generate(prompts)

        # Step 6: Validate output using LLM-as-a-Judge
        is_aligned = self.judge_service.evaluate(request.transcript, raw_sections)
        if not is_aligned:
            logger.error("LLM-as-a-Judge failed: Clinical inaccuracies detected.")
            return GenerateNoteResponse(
                message="Evaluation failed: Generated note did not pass clinical safety reviews."
            )

        logger.info("Clinical note generation pipeline completed successfully.")
        
        # Note: In this phase we return the placeholder message as required by the specifications.
        return GenerateNoteResponse(
            message="Pipeline not implemented yet",
            subjective=raw_sections.get("subjective"),
            objective=raw_sections.get("objective"),
            assessment=raw_sections.get("assessment"),
            plan=raw_sections.get("plan"),
        )
