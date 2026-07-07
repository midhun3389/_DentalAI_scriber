"""
Module defining data models for LLM interaction.

Defines Pydantic models for structured output and token statistics from LLM API calls.
"""

from typing import Optional
from pydantic import BaseModel, Field


class LLMResponse(BaseModel):
    """
    Data model representing the structured result of an LLM generation call.
    """

    success: bool = Field(
        ...,
        description="Indicates whether the API request was completed successfully.",
        examples=[True],
    )
    raw_response: str = Field(
        ...,
        description="The raw string content returned by the model, or the failure error details if success is False.",
        examples=["Subjective: Patient reports throbbing pain..."],
    )
    model: str = Field(
        ...,
        description="The exact model string used for the completion request.",
        examples=["grok-beta"],
    )
    prompt_tokens: Optional[int] = Field(
        None,
        description="The number of input tokens in the prompt context.",
        examples=[1240],
    )
    completion_tokens: Optional[int] = Field(
        None,
        description="The number of generated tokens in the completion.",
        examples=[350],
    )
    total_tokens: Optional[int] = Field(
        None,
        description="Total tokens consumed in the API transaction.",
        examples=[1590],
    )
    finish_reason: Optional[str] = Field(
        None,
        description="The reason the model finished generating (e.g., stop, length).",
        examples=["stop"],
    )
