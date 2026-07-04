"""
Module containing the validation service for raw audio transcripts.

Validates that transcripts are of sufficient length, contain valid vocabulary,
and are not empty or junk data before processing.
"""

from app.models.validation import ValidationResult
from app.utils.logger import logger


# Module-level Constants
MIN_TRANSCRIPT_LENGTH = 20
MAX_TRANSCRIPT_LENGTH = 10000


class ValidationService:
    """
    Validation service to perform rule-based checks on clinical audio transcripts.
    """

    def __init__(self, dental_keywords: list[str] = None) -> None:
        """
        Initializes the validation service with a configurable list of dental keywords.
        """
        if dental_keywords is None:
            self.dental_keywords = [
                "tooth",
                "teeth",
                "molar",
                "incisor",
                "cavity",
                "filling",
                "crown",
                "root canal",
                "gingiva",
                "enamel",
                "dentist",
                "hygiene",
                "extraction",
                "implant",
            ]
        else:
            self.dental_keywords = dental_keywords
        logger.debug("ValidationService initialized.")

    def validate_transcript(self, transcript: str) -> ValidationResult:
        """
        Validates the transcript text against clinical guidelines and constraints.

        Args:
            transcript: The raw transcript text string.

        Returns:
            ValidationResult: Model containing validity status, errors list, and warnings.
        """
        logger.info("Validation started.")
        errors = []
        warnings = []

        # 1. Check for empty transcript
        if not transcript or not transcript.strip():
            errors.append("Transcript must not be empty.")
        else:
            # 2. Character length validations using module-level constants
            transcript_len = len(transcript)
            if transcript_len < MIN_TRANSCRIPT_LENGTH:
                errors.append(f"Transcript must contain at least {MIN_TRANSCRIPT_LENGTH} characters.")
            if transcript_len > MAX_TRANSCRIPT_LENGTH:
                errors.append(f"Transcript must not exceed {MAX_TRANSCRIPT_LENGTH:,} characters.")

            # 3. Case-insensitive dental context check
            transcript_lower = transcript.lower()
            has_dental_term = any(
                keyword.lower() in transcript_lower for keyword in self.dental_keywords
            )
            if not has_dental_term:
                errors.append("Transcript does not appear to be dental-related.")

        # 4. Placeholder for future ASR confidence-score validation
        # TODO: Integrate with ASR metadata pipeline once confidence scores are captured.
        warnings.append("ASR confidence-score validation is not yet implemented.")

        is_valid = len(errors) == 0

        if is_valid:
            logger.info("Validation passed.")
        else:
            # Log all failed validation errors
            for err in errors:
                logger.error("Validation error: %s", err)
            logger.info("Validation failed.")

        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
        )
