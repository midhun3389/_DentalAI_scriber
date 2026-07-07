"""
Module containing the LLM invocation service.

Dispatches prompt payloads to an LLM provider (Grok API) using the OpenAI SDK
and parses the responses into structured LLMResponse data models.
"""

from typing import Optional
from openai import OpenAI, OpenAIError, APIError, APITimeoutError, APIConnectionError, APIStatusError
from app.config import settings
from app.models.prompt import PromptPackage
from app.models.llm import LLMResponse
from app.utils.logger import logger


class LLMService:
    """
    Service responsible for interfacing with the xAI Grok API.
    """

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None, base_url: Optional[str] = None) -> None:
        """
        Initializes the LLM service with model credentials and endpoint configurations.

        Args:
            api_key: Optional Grok API key override. Defaults to settings.GROK_API_KEY.
            model: Optional Grok model name override. Defaults to settings.GROK_MODEL.
            base_url: Optional base URL override. Defaults to settings.GROK_BASE_URL.
        """
        self.api_key = api_key if api_key is not None else settings.GROK_API_KEY
        self.model_name = model if model is not None else settings.GROK_MODEL
        self.base_url = base_url if base_url is not None else settings.GROK_BASE_URL
        logger.debug("LLMService initialized. Model: %s, Base URL: %s", self.model_name, self.base_url)

    def generate(self, prompt: PromptPackage) -> LLMResponse:
        """
        Calls the Grok API completions endpoint using the prompt package.

        Args:
            prompt: Package containing system and user prompts.

        Returns:
            LLMResponse: Structured response model containing success flag, output text or errors,
                        and API consumption metadata.
        """
        logger.info("Initializing LLM completion request for model: %s", self.model_name)

        if not self.api_key or self.api_key == "your_grok_api_key_here":
            logger.error("Grok API key is missing or set to placeholder value.")
            return LLMResponse(
                success=False,
                raw_response="Grok API key is missing. Please configure GROK_API_KEY in the environment.",
                model=self.model_name,
            )

        if not self.base_url:
            logger.error("Grok API Base URL is missing.")
            return LLMResponse(
                success=False,
                raw_response="Grok API Base URL is missing. Please configure GROK_BASE_URL in the environment.",
                model=self.model_name,
            )

        try:
            logger.info("Sending chat completion request to Grok API...")
            client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url,
            )

            completion = client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": prompt.system_prompt},
                    {"role": "user", "content": prompt.user_prompt},
                ],
                timeout=30.0,
            )

            logger.info("Successfully received response from Grok API.")

            if not completion.choices or not completion.choices[0].message:
                logger.error("Received response from LLM, but choices or message is empty.")
                return LLMResponse(
                    success=False,
                    raw_response="Empty response received from LLM.",
                    model=self.model_name,
                )

            content = completion.choices[0].message.content
            if content is None or not content.strip():
                logger.error("Received message from LLM with empty text content.")
                return LLMResponse(
                    success=False,
                    raw_response="Empty response received from LLM.",
                    model=self.model_name,
                )

            # Extract usage stats safely
            prompt_tokens = None
            completion_tokens = None
            total_tokens = None
            if completion.usage:
                prompt_tokens = completion.usage.prompt_tokens
                completion_tokens = completion.usage.completion_tokens
                total_tokens = completion.usage.total_tokens

            finish_reason = completion.choices[0].finish_reason

            return LLMResponse(
                success=True,
                raw_response=content,
                model=completion.model if completion.model else self.model_name,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                finish_reason=finish_reason,
            )

        except APITimeoutError as err:
            logger.error("Grok API request timed out: %s", err)
            return LLMResponse(
                success=False,
                raw_response=f"LLM API request timed out: {err}",
                model=self.model_name,
            )
        except APIConnectionError as err:
            logger.error("Grok API connection failed: %s", err)
            return LLMResponse(
                success=False,
                raw_response=f"LLM API connection failed: {err}",
                model=self.model_name,
            )
        except APIStatusError as err:
            logger.error("Grok API returned non-success status code %s: %s", err.status_code, err.message)
            return LLMResponse(
                success=False,
                raw_response=f"LLM API returned error status {err.status_code}: {err.message}",
                model=self.model_name,
            )
        except APIError as err:
            logger.error("Grok API error occurred: %s", err)
            return LLMResponse(
                success=False,
                raw_response=f"LLM API error: {err}",
                model=self.model_name,
            )
        except Exception as err:
            logger.error("Unexpected error calling LLM API: %s", err)
            return LLMResponse(
                success=False,
                raw_response=f"Unexpected LLM service error: {err}",
                model=self.model_name,
            )
