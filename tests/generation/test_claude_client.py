"""Tests for ClaudeClient with mocked Anthropic client."""

from unittest.mock import MagicMock, patch

from anthropic.types import TextBlock

from src.generation.claude_client import ClaudeClient

_DEFAULT_API_KEY = "test-key-123"
_DEFAULT_MODEL = "claude-sonnet-4-6"
_DEFAULT_MAX_TOKENS = 1024
_DEFAULT_TEMPERATURE = 0.0


def _make_text_block(text: str) -> TextBlock:
    """Create a real TextBlock for testing."""
    return TextBlock(type="text", text=text)


def _build_client(
    mock_anthropic_cls: MagicMock,
    api_key: str = _DEFAULT_API_KEY,
    model: str = _DEFAULT_MODEL,
    max_tokens: int = _DEFAULT_MAX_TOKENS,
    temperature: float = _DEFAULT_TEMPERATURE,
) -> tuple[ClaudeClient, MagicMock]:
    """Build a ClaudeClient with a mocked Anthropic SDK client."""
    mock_sdk_client = MagicMock()
    mock_anthropic_cls.return_value = mock_sdk_client
    client = ClaudeClient(
        api_key=api_key,
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return client, mock_sdk_client


class TestClaudeClient:
    @patch("src.generation.claude_client.anthropic.Anthropic")
    def test_passes_api_key_to_anthropic_client(
        self, mock_anthropic_cls: MagicMock
    ) -> None:
        _build_client(mock_anthropic_cls, api_key="sk-my-key")

        mock_anthropic_cls.assert_called_once_with(api_key="sk-my-key")

    @patch("src.generation.claude_client.anthropic.Anthropic")
    def test_calls_messages_create_with_correct_params(
        self, mock_anthropic_cls: MagicMock
    ) -> None:
        mock_response = MagicMock()
        mock_response.content = [_make_text_block("response text")]

        client, mock_sdk_client = _build_client(mock_anthropic_cls)
        mock_sdk_client.messages.create.return_value = mock_response

        client.complete("test prompt")

        mock_sdk_client.messages.create.assert_called_once_with(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            temperature=0.0,
            messages=[{"role": "user", "content": "test prompt"}],
        )

    @patch("src.generation.claude_client.anthropic.Anthropic")
    def test_prompt_passed_as_user_message(
        self, mock_anthropic_cls: MagicMock
    ) -> None:
        mock_response = MagicMock()
        mock_response.content = [_make_text_block("answer")]

        client, mock_sdk_client = _build_client(mock_anthropic_cls)
        mock_sdk_client.messages.create.return_value = mock_response

        client.complete("my specific prompt")

        call_kwargs = mock_sdk_client.messages.create.call_args[1]
        assert call_kwargs["messages"] == [
            {"role": "user", "content": "my specific prompt"}
        ]

    @patch("src.generation.claude_client.anthropic.Anthropic")
    def test_returns_text_from_first_content_block(
        self, mock_anthropic_cls: MagicMock
    ) -> None:
        mock_response = MagicMock()
        mock_response.content = [
            _make_text_block("The extracted answer"),
            _make_text_block("Should be ignored"),
        ]

        client, mock_sdk_client = _build_client(mock_anthropic_cls)
        mock_sdk_client.messages.create.return_value = mock_response

        result = client.complete("prompt")

        assert result == "The extracted answer"
