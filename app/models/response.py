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

    message: str = Field(
        ...,
        description="Status message or error description of the pipeline execution.",
        examples=["Pipeline not implemented yet"],
    )
    errors: Optional[list[str]] = Field(
        default=None,
        description="List of validation errors if validation fails.",
    )
    subjective: Optional[str] = Field(
        default=None,
        description="Subjective findings (patient chief complaints, history).",
    )
    objective: Optional[str] = Field(
        default=None,
        description="Objective findings (clinical examination, radiographs).",
    )
    assessment: Optional[str] = Field(
        default=None,
        description="Clinical assessment and diagnosis.",
    )
    plan: Optional[str] = Field(
        default=None,
        description="Proposed treatment plan, instructions, and follow-up.",
    )
