"""
Module defining the domain knowledge data models.

Defines Pydantic models for structured representation of clinical dental knowledge configurations.
"""

from typing import Any, Dict
from pydantic import BaseModel, Field


class KnowledgeContext(BaseModel):
    """
    Data model representing the aggregated dental domain knowledge context.
    """

    abbreviations: Dict[str, str] = Field(
        ...,
        description="Dictionary mapping common dental clinical abbreviations to their expanded definitions.",
        examples=[{"MOD": "Mesio-Occluso-Distal", "RCT": "Root Canal Therapy"}],
    )
    terminology: Dict[str, str] = Field(
        ...,
        description="Dictionary mapping dental terms to clinical definitions.",
        examples=[{"caries": "Tooth decay or cavities caused by bacterial activity."}],
    )
    tooth_numbering: Dict[str, Any] = Field(
        ...,
        description="Dictionary defining tooth numbering definitions, specifying systems and mapped values.",
        examples=[{"system": "Universal Numbering System", "teeth": {"1": "Third Molar (Upper Right)"}}],
    )
    soap_template: Dict[str, Any] = Field(
        ...,
        description="Dictionary defining the standard layout and instructions of dental SOAP note sections.",
        examples=[
            {
                "template_name": "Standard Dental SOAP Template",
                "sections": {
                    "Subjective": {
                        "description": "Patient complaint details.",
                        "fields": ["chief_complaint"],
                    }
                },
            }
        ],
    )
