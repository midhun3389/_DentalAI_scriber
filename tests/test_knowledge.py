"""
Unit tests for the KnowledgeService and KnowledgeContext models.

Tests the correctness of JSON loading, missing file errors, invalid JSON parsing,
caching behavior, and structure of the loaded KnowledgeContext.
"""

import json
from pathlib import Path
import pytest
from app.models.knowledge import KnowledgeContext
from app.services.knowledge import KnowledgeService


def test_successful_load_knowledge() -> None:
    """
    Tests that load_knowledge successfully reads, parses, and loads the
    dental domain knowledge configurations from the default app/knowledge directory.
    """
    # Ensure cache is cleared for isolation
    KnowledgeService.clear_cache()

    service = KnowledgeService()
    context = service.load_knowledge()

    # Verify the returned object is a KnowledgeContext
    assert isinstance(context, KnowledgeContext)

    # Verify that the keys of the sub-dictionaries match the actual content
    assert isinstance(context.abbreviations, dict)
    assert "MOD" in context.abbreviations
    assert context.abbreviations["MOD"] == "Mesio-Occluso-Distal"

    assert isinstance(context.terminology, dict)
    assert "caries" in context.terminology
    assert "gingivitis" in context.terminology

    assert isinstance(context.tooth_numbering, dict)
    assert context.tooth_numbering["system"] == "Universal Numbering System"
    assert "teeth" in context.tooth_numbering

    assert isinstance(context.soap_template, dict)
    assert "sections" in context.soap_template


def test_cache_functionality() -> None:
    """
    Tests that subsequent calls to load_knowledge return the cached KnowledgeContext object
    and do not reload files from disk.
    """
    KnowledgeService.clear_cache()

    service = KnowledgeService()
    
    # First call: cache miss, loads from disk
    context1 = service.load_knowledge()
    
    # Second call: cache hit, returns the same object reference
    context2 = service.load_knowledge()
    
    assert context1 is context2


def test_missing_knowledge_file(tmp_path: Path) -> None:
    """
    Tests that a missing knowledge file in the directory raises a FileNotFoundError.
    """
    KnowledgeService.clear_cache()

    # Set up three of the files in a temporary directory
    (tmp_path / "abbreviations.json").write_text('{"M": "Mesial"}', encoding="utf-8")
    (tmp_path / "terminology.json").write_text('{"caries": "decay"}', encoding="utf-8")
    (tmp_path / "tooth_numbering.json").write_text('{"system": "Universal", "teeth": {}}', encoding="utf-8")
    # soap_template.json is missing

    service = KnowledgeService(knowledge_dir=tmp_path)
    
    with pytest.raises(FileNotFoundError) as exc_info:
        service.load_knowledge()

    assert "soap_template.json" in str(exc_info.value)


def test_invalid_json_file(tmp_path: Path) -> None:
    """
    Tests that an invalid JSON file in the directory raises a ValueError.
    """
    KnowledgeService.clear_cache()

    # Set up files, but write malformed/invalid JSON to terminology.json
    (tmp_path / "abbreviations.json").write_text('{"M": "Mesial"}', encoding="utf-8")
    (tmp_path / "terminology.json").write_text('{"caries": "decay"', encoding="utf-8")  # Missing closing brace
    (tmp_path / "tooth_numbering.json").write_text('{"system": "Universal", "teeth": {}}', encoding="utf-8")
    (tmp_path / "soap_template.json").write_text('{"sections": {}}', encoding="utf-8")

    service = KnowledgeService(knowledge_dir=tmp_path)

    with pytest.raises(ValueError) as exc_info:
        service.load_knowledge()

    assert "terminology.json" in str(exc_info.value)
