"""
Module defining API request schemas.

Uses Pydantic to ensure input validation and type safety at the API boundary.
"""

from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class GenerateNoteRequest(BaseModel):
    """
    Request payload schema for dental clinical note generation.
    """

    transcript: str = Field(
        ...,
        description="The raw audio transcript of the dentist-patient encounter.",
        min_length=10,
        examples=["Patient presents with pain in the upper right quadrant..."],
    )
    metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional context such as patient_id, dentist_name, or visit_date.",
        examples=[{"patient_id": "P-10023", "dentist_name": "Dr. Sarah Jenkins"}],
    )
