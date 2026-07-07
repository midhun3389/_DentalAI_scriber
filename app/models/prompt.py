"""
Module defining data models for prompt engineering.

Defines Pydantic models for representing transcripts post-processing and packaged prompts.
"""

from pydantic import BaseModel, Field


class ProcessedTranscript(BaseModel):
    """
    Data model representing a preprocessed and normalized dental encounter transcript.
    """

    cleaned_transcript: str = Field(
        ...,
        description="The preprocessed, normalized, and cleaned transcript text ready for prompting.",
        examples=["Patient presents with pain in the upper right quadrant..."],
    )


class PromptPackage(BaseModel):
    """
    Data model representing the fully assembled prompts package to be dispatched to the LLM.
    """

    system_prompt: str = Field(
        ...,
        description="The clinical guidelines and role instructions prompt for the LLM system context.",
        examples=["You are an expert dental clinical transcriber..."],
    )
    user_prompt: str = Field(
        ...,
        description="The input user prompt with transcript and knowledge context placeholders replaced.",
        examples=["Here is the raw transcript..."],
    )
    final_prompt: str = Field(
        ...,
        description="The merged assembly of system and user prompts representing the unified call context.",
        examples=["System Prompt:\n...\n\nUser Prompt:\n..."],
    )
