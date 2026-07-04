"""
Module defining API response schemas.

Provides typed structures for serialized outputs returned by the API endpoints.
"""

from typing import Optional
from pydantic import BaseModel, Field


class GenerateNoteResponse(BaseModel):
    """
    Response payload schema for the dental clinical note generation API.
    """

    success: bool = Field(
        ...,
        description="Indicates whether the note generation request was successful (validation passed).",
        examples=[True],
    )
    message: str = Field(
        ...,
        description="Status message or error description of the pipeline execution.",
        examples=["Validation passed. Remaining pipeline is not implemented yet."],
    )
    errors: Optional[list[str]] = Field(
        default=None,
        description="List of validation errors if validation fails.",
    )
