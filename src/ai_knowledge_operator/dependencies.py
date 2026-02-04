"""FastAPI dependency factories — wires config into concrete services.

This module is the single place where Settings values are translated into
runtime objects (clients, connections, …).  Route handlers stay decoupled
from concrete implementations and can be tested with lightweight fakes.
"""

from fastapi import Depends

from ai_knowledge_operator.config import Settings, get_settings
from ai_knowledge_operator.llm import OpenAIClient
from ai_knowledge_operator.llm.client import LLMClient


def get_llm_client(settings: Settings = Depends(get_settings)) -> LLMClient:
    """Construct and return the configured LLM client.

    ``settings`` is resolved by FastAPI's DI container via ``Depends`` —
    it is never treated as a request-body field.

    The returned object satisfies the ``LLMClient`` protocol, so routes
    never import a provider-specific class directly.
    """
    return OpenAIClient(api_key=settings.openai_api_key, model=settings.llm_model)
