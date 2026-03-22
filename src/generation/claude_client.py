"""Wrapper around the Anthropic SDK for calling Claude."""

import logging

import anthropic
from anthropic.types import TextBlock

logger = logging.getLogger(__name__)


class ClaudeClient:
    """Thin wrapper around the Anthropic client for LLM completions."""

    def __init__(
        self,
        api_key: str,
        model: str,
        max_tokens: int,
        temperature: float,
    ) -> None:
        if api_key:
            self._client = anthropic.Anthropic(api_key=api_key)
        else:
            self._client = anthropic.Anthropic()
        self._model = model
        self._max_tokens = max_tokens
        self._temperature = temperature

    def complete(self, prompt: str) -> str:
        """Send a prompt to Claude and return the text response."""
        response = self._client.messages.create(
            model=self._model,
            max_tokens=self._max_tokens,
            temperature=self._temperature,
            messages=[{"role": "user", "content": prompt}],
        )
        block = response.content[0]
        assert isinstance(block, TextBlock)
        logger.info("Received response with %d characters", len(block.text))
        return block.text
