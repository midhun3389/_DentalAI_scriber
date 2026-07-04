"""
Module defining validation data models.

Defines Pydantic models for verifying the clinical validity of incoming transcripts.
"""

from pydantic import BaseModel, Field


class ValidationResult(BaseModel):
    """
    Result of the rule-based transcript validation checks.
    """

    is_valid: bool = Field(
        ...,
        description="True if the transcript passed all validation rules, False otherwise.",
    )
    errors: list[str] = Field(
        default_factory=list,
        description="List of validation failure error messages.",
    )
    warnings: list[str] = Field(
        default_factory=list,
        description="List of validation warning messages, such as feature placeholders.",
    )
