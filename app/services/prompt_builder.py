"""
Module containing the prompt builder service.

Combines system and user templates with cleaned transcripts and clinical
knowledge context to assemble high-fidelity prompts for the LLM.
"""

from pathlib import Path
from typing import Optional
from app.models.knowledge import KnowledgeContext
from app.models.prompt import ProcessedTranscript, PromptPackage
from app.utils.logger import logger


class PromptBuilderService:
    """
    Service responsible for loading prompt templates and assembling finalized prompt packages.
    """

    def __init__(self, prompts_dir: Optional[Path] = None) -> None:
        """
        Initializes the prompt builder service with a target template directory.

        Args:
            prompts_dir: Optional Path to the directory containing template text files.
                         Defaults to app/prompts directory.
        """
        if prompts_dir is None:
            self.prompts_dir = Path(__file__).resolve().parent.parent / "prompts"
        else:
            self.prompts_dir = Path(prompts_dir)
        logger.debug("PromptBuilderService initialized with directory: %s", self.prompts_dir)

    def build_prompt(self, transcript: ProcessedTranscript, knowledge: KnowledgeContext) -> PromptPackage:
        """
        Loads prompt templates, replaces placeholders, and packages the result.

        Args:
            transcript: The preprocessed and cleaned transcript data model.
            knowledge: The parsed dental domain knowledge context data model.

        Returns:
            PromptPackage: Package containing system, user, and assembled final prompts.
        """
        logger.info("Starting prompt package build process...")

        system_prompt = self._load_system_prompt()
        user_prompt_template = self._load_user_prompt()

        # Inject transcript and knowledge context into the user prompt template
        user_prompt = self._inject_transcript(user_prompt_template, transcript.cleaned_transcript)
        user_prompt = self._inject_knowledge(user_prompt, knowledge)

        final_prompt = self._assemble_prompt(system_prompt, user_prompt)

        logger.info("Successfully built prompt package.")
        return PromptPackage(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            final_prompt=final_prompt,
        )

    def _load_system_prompt(self) -> str:
        """
        Loads the system prompt from the configured prompts directory.

        Returns:
            str: The system prompt content.
        """
        return self._read_prompt_file(self.prompts_dir / "system_prompt.txt")

    def _load_user_prompt(self) -> str:
        """
        Loads the user prompt template from the configured prompts directory.

        Returns:
            str: The user prompt template content.
        """
        return self._read_prompt_file(self.prompts_dir / "user_prompt.txt")

    def _inject_transcript(self, template: str, cleaned_transcript: str) -> str:
        """
        Replaces the {{transcript}} placeholder in the user prompt template.

        Args:
            template: The raw user prompt template containing placeholders.
            cleaned_transcript: The preprocessed/cleaned transcript string.

        Returns:
            str: The template with transcript injected.
        """
        logger.info("Injecting transcript into user prompt template.")
        if "{{transcript}}" not in template:
            logger.warning("Placeholder '{{transcript}}' not found in user prompt template.")
        return template.replace("{{transcript}}", cleaned_transcript)

    def _inject_knowledge(self, template: str, knowledge: KnowledgeContext) -> str:
        """
        Formats the KnowledgeContext object and replaces the {{knowledge}} placeholder.

        Args:
            template: The user prompt template.
            knowledge: The domain knowledge context.

        Returns:
            str: The template with knowledge injected.
        """
        logger.info("Injecting formatted clinical knowledge into user prompt template.")
        formatted_knowledge = self._format_knowledge(knowledge)
        if "{{knowledge}}" not in template:
            logger.warning("Placeholder '{{knowledge}}' not found in user prompt template.")
        return template.replace("{{knowledge}}", formatted_knowledge)

    def _assemble_prompt(self, system_prompt: str, user_prompt: str) -> str:
        """
        Assembles both system and user prompts into a single consolidated representation.

        Args:
            system_prompt: Expanded system prompt.
            user_prompt: Expanded user prompt.

        Returns:
            str: Assembled prompt text.
        """
        logger.info("Assembling final unified prompt context.")
        return f"System Prompt:\n{system_prompt}\n\nUser Prompt:\n{user_prompt}"

    def _read_prompt_file(self, file_path: Path) -> str:
        """
        Helper method to locate, validate, and read prompt template files.

        Args:
            file_path: Absolute Path to the file.

        Returns:
            str: Stripped file content.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the file is empty.
            RuntimeError: If read error occurs.
        """
        logger.info("Attempting to load prompt file: %s", file_path)

        if not file_path.exists():
            logger.error("Prompt file not found: %s", file_path)
            raise FileNotFoundError(f"Prompt template file '{file_path.name}' not found at path: {file_path}")

        try:
            content = file_path.read_text(encoding="utf-8").strip()
        except Exception as err:
            logger.error("Unexpected error reading prompt file %s: %s", file_path, err)
            raise RuntimeError(f"Unexpected error reading prompt template file '{file_path.name}': {err}") from err

        if not content:
            logger.error("Prompt file is empty: %s", file_path)
            raise ValueError(f"Prompt template file '{file_path.name}' is empty.")

        logger.info("Successfully loaded prompt file: %s", file_path.name)
        return content

    def _format_knowledge(self, knowledge: KnowledgeContext) -> str:
        """
        Formats dental knowledge context into a clean, human-readable structured layout.

        Args:
            knowledge: The raw KnowledgeContext data model.

        Returns:
            str: Human-readable representation of knowledge context.
        """
        lines = []

        # 1. Abbreviations
        lines.append("## CLINICAL ABBREVIATIONS")
        if knowledge.abbreviations:
            for k, v in sorted(knowledge.abbreviations.items()):
                lines.append(f"- {k}: {v}")
        else:
            lines.append("(None configured)")

        # 2. Terminology
        lines.append("\n## CLINICAL TERMINOLOGY")
        if knowledge.terminology:
            for k, v in sorted(knowledge.terminology.items()):
                lines.append(f"- {k}: {v}")
        else:
            lines.append("(None configured)")

        # 3. Tooth Numbering
        lines.append("\n## TOOTH NUMBERING SYSTEM")
        system_name = knowledge.tooth_numbering.get("system", "Universal Tooth Numbering System")
        lines.append(f"System: {system_name}")
        teeth_map = knowledge.tooth_numbering.get("teeth", {})
        if teeth_map:
            lines.append("Mappings:")
            for num, desc in sorted(teeth_map.items(), key=lambda x: int(x[0]) if x[0].isdigit() else x[0]):
                lines.append(f"  - Tooth {num}: {desc}")
        else:
            lines.append("Mappings: (None configured)")

        # 4. SOAP Template
        lines.append("\n## SOAP NOTE STRUCTURE")
        template_name = knowledge.soap_template.get("template_name", "Standard SOAP Template")
        lines.append(f"Template Name: {template_name}")
        sections = knowledge.soap_template.get("sections", {})
        if sections:
            lines.append("Section Guidelines:")
            for sec, details in sections.items():
                desc = details.get("description", "")
                fields = ", ".join(details.get("fields", []))
                lines.append(f"  - {sec}: {desc} (Required Fields: {fields})")
        else:
            lines.append("Section Guidelines: (None configured)")

        return "\n".join(lines)
