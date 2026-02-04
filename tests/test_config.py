"""Tests for the centralised Settings module."""

import pytest
from pydantic import ValidationError

from ai_knowledge_operator.config import Settings

# ---------------------------------------------------------------------------
# Default values
# ---------------------------------------------------------------------------


def test_settings_defaults() -> None:
    """Settings must expose sane defaults for local development."""
    settings = Settings()

    assert settings.app_env == "dev"
    assert settings.app_host == "0.0.0.0"
    assert settings.app_port == 8000
    assert settings.app_debug is True


# ---------------------------------------------------------------------------
# Environment override
# ---------------------------------------------------------------------------


def test_settings_override_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Values set in environment variables must override defaults."""
    monkeypatch.setenv("APP_ENV", "prod")
    monkeypatch.setenv("APP_PORT", "9090")
    monkeypatch.setenv("APP_DEBUG", "false")

    settings = Settings()

    assert settings.app_env == "prod"
    assert settings.app_port == 9090
    assert settings.app_debug is False


# ---------------------------------------------------------------------------
# Derived helpers
# ---------------------------------------------------------------------------


def test_is_production_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    """is_production must reflect the active environment."""
    monkeypatch.setenv("APP_ENV", "prod")
    assert Settings().is_production is True

    monkeypatch.setenv("APP_ENV", "dev")
    assert Settings().is_production is False


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def test_invalid_env_value_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    """An invalid APP_ENV value must be rejected at validation time."""
    monkeypatch.setenv("APP_ENV", "staging")  # not in Literal["dev", "prod"]

    with pytest.raises(ValidationError):
        Settings()


def test_invalid_port_type_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    """A non-integer APP_PORT must be rejected at validation time."""
    monkeypatch.setenv("APP_PORT", "not-a-number")

    with pytest.raises(ValidationError):
        Settings()
