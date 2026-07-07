"""
Module containing the dental knowledge base service.

Provides lookup mechanisms for abbreviations, tooth numbering systems,
terminology definitions, and SOAP note templates.
"""

import json
from pathlib import Path
from typing import Any, ClassVar, Dict, Optional
from app.models.knowledge import KnowledgeContext
from app.utils.logger import logger


class KnowledgeService:
    """
    Service for querying, loading, and caching dental knowledge configurations.
    """

    _cached_context: ClassVar[Optional[KnowledgeContext]] = None

    def __init__(self, knowledge_dir: Optional[Path] = None) -> None:
        """
        Initializes the knowledge service with a specific directory path.

        Args:
            knowledge_dir: Optional custom Path to knowledge JSON files.
                           Defaults to app/knowledge directory.
        """
        if knowledge_dir is None:
            self.knowledge_dir = Path(__file__).resolve().parent.parent / "knowledge"
        else:
            self.knowledge_dir = Path(knowledge_dir)
        logger.debug("KnowledgeService initialized with directory: %s", self.knowledge_dir)

    @classmethod
    def clear_cache(cls) -> None:
        """
        Clears the in-memory cache of the KnowledgeContext.
        """
        cls._cached_context = None
        logger.debug("KnowledgeService cache cleared.")

    def load_knowledge(self) -> KnowledgeContext:
        """
        Loads the dental knowledge context. Subsequent calls retrieve the cached object.

        Returns:
            KnowledgeContext: The loaded and parsed dental knowledge context.
        """
        if KnowledgeService._cached_context is not None:
            logger.info("Retrieved dental knowledge context from cache.")
            return KnowledgeService._cached_context

        logger.info("Dental knowledge context cache miss. Loading knowledge from disk...")
        abbreviations = self._load_abbreviations()
        terminology = self._load_terminology()
        tooth_numbering = self._load_tooth_numbering()
        soap_template = self._load_soap_template()

        context = KnowledgeContext(
            abbreviations=abbreviations,
            terminology=terminology,
            tooth_numbering=tooth_numbering,
            soap_template=soap_template,
        )
        KnowledgeService._cached_context = context
        logger.info("Successfully loaded and cached dental knowledge context.")
        return context

    def _load_json_file(self, filename: str) -> Dict[str, Any]:
        """
        Helper method to locate, validate, and parse a JSON knowledge file.

        Args:
            filename: The name of the file to load.

        Returns:
            Dict[str, Any]: The parsed JSON content.

        Raises:
            FileNotFoundError: If the target file does not exist.
            ValueError: If the file exists but has invalid JSON content.
        """
        file_path = self.knowledge_dir / filename
        logger.info("Attempting to load knowledge file: %s", file_path)

        if not file_path.exists():
            logger.error("Knowledge file not found: %s", file_path)
            raise FileNotFoundError(f"Knowledge file '{filename}' not found at path: {file_path}")

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            logger.info("Successfully loaded knowledge file: %s", filename)
            return data
        except json.JSONDecodeError as err:
            logger.error("JSON parsing failed for file %s: %s", filename, err)
            raise ValueError(f"Invalid JSON format in file '{filename}': {err}") from err
        except Exception as err:
            logger.error("Unexpected error loading knowledge file %s: %s", filename, err)
            raise RuntimeError(f"Unexpected error loading knowledge file '{filename}': {err}") from err

    def _load_abbreviations(self) -> Dict[str, str]:
        """
        Loads the dental abbreviations dictionary.

        Returns:
            Dict[str, str]: Abbreviations mapping.
        """
        return self._load_json_file("abbreviations.json")

    def _load_terminology(self) -> Dict[str, str]:
        """
        Loads the dental terminology dictionary.

        Returns:
            Dict[str, str]: Terminology definition mapping.
        """
        return self._load_json_file("terminology.json")

    def _load_tooth_numbering(self) -> Dict[str, Any]:
        """
        Loads the tooth numbering mapping rules.

        Returns:
            Dict[str, Any]: Tooth numbering configuration.
        """
        return self._load_json_file("tooth_numbering.json")

    def _load_soap_template(self) -> Dict[str, Any]:
        """
        Loads the structural SOAP note templates.

        Returns:
            Dict[str, Any]: SOAP note layout definitions.
        """
        return self._load_json_file("soap_template.json")
