"""
Unit tests for PromptBuilderService and PromptPackage.
"""

from pathlib import Path
import pytest
from app.models.knowledge import KnowledgeContext
from app.models.prompt import ProcessedTranscript, PromptPackage
from app.services.prompt_builder import PromptBuilderService


@pytest.fixture
def dummy_knowledge() -> KnowledgeContext:
    """Fixture providing a minimal valid KnowledgeContext."""
    return KnowledgeContext(
        abbreviations={"MOD": "Mesio-Occluso-Distal"},
        terminology={"caries": "Tooth decay"},
        tooth_numbering={"system": "Universal System", "teeth": {"3": "First Molar"}},
        soap_template={
            "template_name": "Standard Template",
            "sections": {
                "Subjective": {"description": "Complaint details.", "fields": ["cc"]}
            }
        }
    )


@pytest.fixture
def dummy_transcript() -> ProcessedTranscript:
    """Fixture providing a ProcessedTranscript."""
    return ProcessedTranscript(cleaned_transcript="Patient has pain in tooth 3.")


def test_successful_prompt_building(dummy_transcript: ProcessedTranscript, dummy_knowledge: KnowledgeContext) -> None:
    """
    Tests that build_prompt successfully loads actual prompt files,
    replaces templates, and packages them correctly.
    """
    service = PromptBuilderService()
    package = service.build_prompt(transcript=dummy_transcript, knowledge=dummy_knowledge)

    assert isinstance(package, PromptPackage)
    assert package.system_prompt is not None
    assert "You are an expert dental clinical transcriber" in package.system_prompt

    assert "Patient has pain in tooth 3." in package.user_prompt
    assert "CLINICAL ABBREVIATIONS" in package.user_prompt
    assert "MOD: Mesio-Occluso-Distal" in package.user_prompt
    assert "caries: Tooth decay" in package.user_prompt

    assert package.final_prompt.startswith("System Prompt:")
    assert package.user_prompt in package.final_prompt


def test_missing_prompt_files(tmp_path: Path, dummy_transcript: ProcessedTranscript, dummy_knowledge: KnowledgeContext) -> None:
    """
    Tests that a FileNotFoundError is raised when a prompt file is missing.
    """
    # Write only user_prompt.txt, missing system_prompt.txt
    (tmp_path / "user_prompt.txt").write_text("Hello {{transcript}}", encoding="utf-8")

    service = PromptBuilderService(prompts_dir=tmp_path)

    with pytest.raises(FileNotFoundError) as exc_info:
        service.build_prompt(transcript=dummy_transcript, knowledge=dummy_knowledge)

    assert "system_prompt.txt" in str(exc_info.value)


def test_empty_prompt_file(tmp_path: Path, dummy_transcript: ProcessedTranscript, dummy_knowledge: KnowledgeContext) -> None:
    """
    Tests that a ValueError is raised when a prompt template is empty.
    """
    (tmp_path / "system_prompt.txt").write_text("   ", encoding="utf-8")  # Empty or only whitespace
    (tmp_path / "user_prompt.txt").write_text("Hello {{transcript}}", encoding="utf-8")

    service = PromptBuilderService(prompts_dir=tmp_path)

    with pytest.raises(ValueError) as exc_info:
        service.build_prompt(transcript=dummy_transcript, knowledge=dummy_knowledge)

    assert "system_prompt.txt" in str(exc_info.value)
    assert "is empty" in str(exc_info.value)


def test_placeholder_replacement(tmp_path: Path, dummy_transcript: ProcessedTranscript, dummy_knowledge: KnowledgeContext) -> None:
    """
    Verifies that build_prompt correctly replaces placeholders in the user prompt.
    """
    (tmp_path / "system_prompt.txt").write_text("System instructions", encoding="utf-8")
    (tmp_path / "user_prompt.txt").write_text("Transcript: {{transcript}} and Knowledge: {{knowledge}}", encoding="utf-8")

    service = PromptBuilderService(prompts_dir=tmp_path)
    package = service.build_prompt(transcript=dummy_transcript, knowledge=dummy_knowledge)

    assert "Transcript: Patient has pain in tooth 3." in package.user_prompt
    assert "Knowledge: ## CLINICAL ABBREVIATIONS" in package.user_prompt


def test_final_prompt_assembly(tmp_path: Path, dummy_transcript: ProcessedTranscript, dummy_knowledge: KnowledgeContext) -> None:
    """
    Validates final prompt assembly composition.
    """
    (tmp_path / "system_prompt.txt").write_text("System instructions text", encoding="utf-8")
    (tmp_path / "user_prompt.txt").write_text("User template text", encoding="utf-8")

    service = PromptBuilderService(prompts_dir=tmp_path)
    package = service.build_prompt(transcript=dummy_transcript, knowledge=dummy_knowledge)

    expected_assembly = "System Prompt:\nSystem instructions text\n\nUser Prompt:\nUser template text"
    assert package.final_prompt == expected_assembly
