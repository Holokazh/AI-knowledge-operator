"""LLM client abstraction and OpenAI implementation.

Design decisions
----------------
* ``LLMClient`` is a *structural* Protocol — no base-class coupling.
  Any object that exposes ``complete()`` with the right signature is a
  valid client.  Swapping providers requires zero changes in calling code.
* ``OpenAIClient`` is ``async``-first.  FastAPI routes can ``await`` it
  directly without thread-pool overhead.
* The API key is consumed once at construction and handed to the
  ``openai.AsyncOpenAI`` instance.  It is never stored as a plain string
  on this object.

Security
--------
* The key is passed in via ``SecretStr`` and extracted with
  ``.get_secret_value()`` only when the upstream SDK needs it.
* User input reaches the model exclusively as a ``user``-role message —
  never concatenated into the system prompt.  This is the primary defence
  against prompt-injection attacks.
"""

from typing import Protocol, runtime_checkable

from openai import AsyncOpenAI
from pydantic import SecretStr

# ---------------------------------------------------------------------------
# Message type — lightweight, provider-agnostic
# ---------------------------------------------------------------------------


class Message:
    """A single conversation turn, decoupled from any provider's type."""

    __slots__ = ("role", "content")

    def __init__(self, role: str, content: str) -> None:
        self.role = role
        self.content = content


# ---------------------------------------------------------------------------
# Protocol (interface)
# ---------------------------------------------------------------------------


@runtime_checkable
class LLMClient(Protocol):
    """Provider-agnostic interface for language-model interactions."""

    async def complete(self, messages: list[Message]) -> str:
        """Send a list of messages and return the model's text reply.

        Raises
        ------
        Exception
            Any provider-specific error is allowed to propagate; the caller
            is responsible for handling it.
        """
        ...  # pragma: no cover


# ---------------------------------------------------------------------------
# OpenAI implementation
# ---------------------------------------------------------------------------


class OpenAIClient:
    """Async LLM client backed by the OpenAI API.

    Parameters
    ----------
    api_key : SecretStr
        The secret key — extracted internally, never stored in plain text.
    model : str
        OpenAI model identifier (e.g. ``"gpt-4o-mini"``).
    """

    def __init__(self, api_key: SecretStr, model: str) -> None:
        self._model = model
        # Key is extracted here and passed directly to the SDK.
        # This object holds no plain-text copy of the secret.
        self._client = AsyncOpenAI(api_key=api_key.get_secret_value())

    async def complete(self, messages: list[Message]) -> str:
        """Forward messages to OpenAI and return the assistant's reply."""
        sdk_messages = [{"role": m.role, "content": m.content} for m in messages]

        response = await self._client.chat.completions.create(
            model=self._model,
            messages=sdk_messages,  # type: ignore[arg-type]
        )

        # The API guarantees at least one choice when not streaming.
        content = response.choices[0].message.content
        if content is None:  # pragma: no cover — defensive
            raise ValueError("OpenAI returned an empty response")
        return content
