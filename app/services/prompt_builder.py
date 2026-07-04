"""
Module containing the prompt builder service.

Combines system and user templates with cleaned transcripts and clinical
knowledge context to assemble high-fidelity prompts for the LLM.
"""

from typing import Dict, Any
from app.utils.logger import logger


class PromptBuilderService:
    """
    Placeholder class for prompt assembly operations.
    """

    def __init__(self) -> None:
        """
        Initializes the prompt builder service.
        """
        # TODO: Load template text files:
        # - app/prompts/system_prompt.txt
        # - app/prompts/user_prompt.txt
        logger.debug("PromptBuilderService initialized.")

    def build_prompts(self, cleaned_transcript: str, context: Dict[str, Any]) -> Dict[str, str]:
        """
        Builds the system and user prompts to be dispatched to the LLM.

        Args:
            cleaned_transcript: Preprocessed transcript text.
            context: Formatted context strings containing abbreviations and tooth data.

        Returns:
            Dict[str, str]: A dictionary with 'system' and 'user' prompt strings.
        """
        # TODO: Render template variables, inserting the cleaned transcript
        # and injected knowledge terms, formatting them properly.
        logger.info("Executing placeholder prompt assembly...")
        return {
            "system": "Placeholder system prompt",
            "user": f"Placeholder user prompt with transcript: {cleaned_transcript[:20]}...",
        }
