"""
Unit tests for LLMService, mocking xAI Grok API calls.
"""

from unittest.mock import patch, MagicMock
import pytest
from openai import APITimeoutError, APIConnectionError, APIStatusError
from httpx import Request, Response
from app.models.prompt import PromptPackage
from app.models.llm import LLMResponse
from app.services.llm_service import LLMService


@pytest.fixture
def dummy_prompt() -> PromptPackage:
    """Fixture providing a minimal PromptPackage."""
    return PromptPackage(
        system_prompt="System instructions",
        user_prompt="User text",
        final_prompt="System:\n...\n\nUser:\n..."
    )


@patch("app.services.llm_service.OpenAI")
def test_generate_success(mock_openai_class: MagicMock, dummy_prompt: PromptPackage) -> None:
    """
    Tests that a successful Grok API response parses properly and retains token statistics.
    """
    mock_client = MagicMock()
    mock_openai_class.return_value = mock_client

    # Set up mock response choice, usage, and finish reason
    mock_message = MagicMock()
    mock_message.content = "Generated clinical SOAP note."
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    mock_choice.finish_reason = "stop"

    mock_usage = MagicMock()
    mock_usage.prompt_tokens = 150
    mock_usage.completion_tokens = 80
    mock_usage.total_tokens = 230

    mock_completion = MagicMock()
    mock_completion.choices = [mock_choice]
    mock_completion.usage = mock_usage
    mock_completion.model = "grok-beta"

    mock_client.chat.completions.create.return_value = mock_completion

    service = LLMService(api_key="valid_test_key", model="grok-beta")
    response = service.generate(dummy_prompt)

    assert isinstance(response, LLMResponse)
    assert response.success is True
    assert response.raw_response == "Generated clinical SOAP note."
    assert response.model == "grok-beta"
    assert response.prompt_tokens == 150
    assert response.completion_tokens == 80
    assert response.total_tokens == 230
    assert response.finish_reason == "stop"

    mock_client.chat.completions.create.assert_called_once_with(
        model="grok-beta",
        messages=[
            {"role": "system", "content": "System instructions"},
            {"role": "user", "content": "User text"},
        ],
        timeout=30.0
    )


def test_generate_missing_api_key(dummy_prompt: PromptPackage) -> None:
    """
    Tests that generate returns a failed LLMResponse if API key is missing.
    """
    # Empty API key
    service = LLMService(api_key="")
    response = service.generate(dummy_prompt)

    assert isinstance(response, LLMResponse)
    assert response.success is False
    assert "missing" in response.raw_response.lower()


@patch("app.services.llm_service.OpenAI")
def test_generate_timeout(mock_openai_class: MagicMock, dummy_prompt: PromptPackage) -> None:
    """
    Tests that an APITimeoutError returns a failed LLMResponse.
    """
    mock_client = MagicMock()
    mock_openai_class.return_value = mock_client

    # Simulate timeout
    mock_client.chat.completions.create.side_effect = APITimeoutError(
        request=Request("POST", "https://api.x.ai/v1/chat/completions")
    )

    service = LLMService(api_key="valid_key")
    response = service.generate(dummy_prompt)

    assert isinstance(response, LLMResponse)
    assert response.success is False
    assert "timed out" in response.raw_response.lower()


@patch("app.services.llm_service.OpenAI")
def test_generate_empty_response(mock_openai_class: MagicMock, dummy_prompt: PromptPackage) -> None:
    """
    Tests that an empty completion response generates a structured failure.
    """
    mock_client = MagicMock()
    mock_openai_class.return_value = mock_client

    # Simulate empty content
    mock_message = MagicMock()
    mock_message.content = ""  # Empty string response
    mock_choice = MagicMock()
    mock_choice.message = mock_message

    mock_completion = MagicMock()
    mock_completion.choices = [mock_choice]
    mock_completion.model = "grok-beta"
    mock_completion.usage = None

    mock_client.chat.completions.create.return_value = mock_completion

    service = LLMService(api_key="valid_key")
    response = service.generate(dummy_prompt)

    assert isinstance(response, LLMResponse)
    assert response.success is False
    assert "empty response" in response.raw_response.lower()


@patch("app.services.llm_service.OpenAI")
def test_generate_api_connection_error(mock_openai_class: MagicMock, dummy_prompt: PromptPackage) -> None:
    """
    Tests that APIConnectionError returns a failed LLMResponse.
    """
    mock_client = MagicMock()
    mock_openai_class.return_value = mock_client

    # Simulate APIConnectionError
    mock_client.chat.completions.create.side_effect = APIConnectionError(
        message="Connection failed",
        request=Request("POST", "https://api.x.ai/v1/chat/completions")
    )

    service = LLMService(api_key="valid_key")
    response = service.generate(dummy_prompt)

    assert isinstance(response, LLMResponse)
    assert response.success is False
    assert "connection failed" in response.raw_response.lower()


@patch("app.services.llm_service.OpenAI")
def test_generate_api_status_error(mock_openai_class: MagicMock, dummy_prompt: PromptPackage) -> None:
    """
    Tests that APIStatusError (e.g. status code 401 Unauthorized) returns a failed LLMResponse.
    """
    mock_client = MagicMock()
    mock_openai_class.return_value = mock_client

    # Simulate APIStatusError
    mock_client.chat.completions.create.side_effect = APIStatusError(
        message="Unauthorized access",
        response=Response(status_code=401, request=Request("POST", "https://api.x.ai/v1/chat/completions")),
        body=None
    )

    service = LLMService(api_key="valid_key")
    response = service.generate(dummy_prompt)

    assert isinstance(response, LLMResponse)
    assert response.success is False
    assert "401" in response.raw_response
    assert "Unauthorized" in response.raw_response
