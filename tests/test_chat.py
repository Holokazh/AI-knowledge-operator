"""Tests for the POST /llm/chat endpoint.

All tests use a fake LLM client — no real API calls are made.
The fake is injected via FastAPI's dependency_overrides mechanism,
which keeps tests fast, deterministic, and completely offline.
"""

import pytest
from fastapi.testclient import TestClient

from ai_knowledge_operator.dependencies import get_llm_client
from ai_knowledge_operator.llm.client import Message
from ai_knowledge_operator.main import app

# ---------------------------------------------------------------------------
# Fake client — satisfies the LLMClient Protocol without network I/O
# ---------------------------------------------------------------------------


class FakeLLMClient:
    """Records every call for assertion; returns a canned reply."""

    def __init__(self) -> None:
        self.last_messages: list[Message] = []

    async def complete(self, messages: list[Message]) -> str:
        self.last_messages = messages
        return "fake reply"


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def fake_client() -> FakeLLMClient:
    """Fresh fake client instance per test."""
    return FakeLLMClient()


@pytest.fixture()
def client(fake_client: FakeLLMClient) -> TestClient:
    """Test client with the LLM dependency overridden by the fake."""
    app.dependency_overrides[get_llm_client] = lambda: fake_client
    yield TestClient(app)  # type: ignore[misc]
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------


def test_chat_returns_200(client: TestClient) -> None:
    """A well-formed request must succeed with HTTP 200."""
    response = client.post("/llm/chat", json={"user_message": "Hello"})
    assert response.status_code == 200


def test_chat_response_contains_reply(client: TestClient) -> None:
    """The response body must expose the model's reply."""
    response = client.post("/llm/chat", json={"user_message": "Hello"})
    assert response.json()["reply"] == "fake reply"


# ---------------------------------------------------------------------------
# Message structure — prompt-injection guard
# ---------------------------------------------------------------------------


def test_chat_sends_system_and_user_messages(
    client: TestClient, fake_client: FakeLLMClient
) -> None:
    """The client must receive exactly two messages: system prompt then user input.

    This guarantees that user input is never merged into the system prompt,
    which is the structural defence against prompt-injection.
    """
    client.post("/llm/chat", json={"user_message": "test input"})

    assert len(fake_client.last_messages) == 2
    assert fake_client.last_messages[0].role == "system"
    assert fake_client.last_messages[1].role == "user"
    assert fake_client.last_messages[1].content == "test input"


# ---------------------------------------------------------------------------
# Input validation (422 cases)
# ---------------------------------------------------------------------------


def test_chat_rejects_empty_message(client: TestClient) -> None:
    """An empty user_message must be rejected before reaching the LLM."""
    response = client.post("/llm/chat", json={"user_message": ""})
    assert response.status_code == 422


def test_chat_rejects_oversized_message(client: TestClient) -> None:
    """A message exceeding 4096 characters must be rejected."""
    response = client.post("/llm/chat", json={"user_message": "x" * 4097})
    assert response.status_code == 422


def test_chat_rejects_missing_field(client: TestClient) -> None:
    """A request body without user_message must be rejected."""
    response = client.post("/llm/chat", json={})
    assert response.status_code == 422
