"""Tests for the /health endpoint."""

import pytest
from fastapi.testclient import TestClient

from ai_knowledge_operator import __version__
from ai_knowledge_operator.main import app

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def client() -> TestClient:
    """Synchronous test client wrapping the FastAPI app."""
    return TestClient(app)


# ---------------------------------------------------------------------------
# Health endpoint
# ---------------------------------------------------------------------------


def test_health_returns_200(client: TestClient) -> None:
    """The /health endpoint must respond with HTTP 200."""
    response = client.get("/health")
    assert response.status_code == 200


def test_health_payload_structure(client: TestClient) -> None:
    """The response body must contain status, version, and environment."""
    response = client.get("/health")
    body = response.json()

    assert body["status"] == "ok"
    assert body["version"] == __version__
    assert body["environment"] in ("dev", "prod")
