"""FastAPI application factory and entry point."""

from fastapi import FastAPI

from ai_knowledge_operator import __version__
from ai_knowledge_operator.config import get_settings
from ai_knowledge_operator.routes import chat, health

# ---------------------------------------------------------------------------
# Settings are validated once at startup — fail fast on bad config
# ---------------------------------------------------------------------------
settings = get_settings()

app = FastAPI(
    title="AI Knowledge Operator",
    description="Modular AI system: LLM · RAG · Agents · MCP",
    version=__version__,
    debug=settings.app_debug,
)

# ---------------------------------------------------------------------------
# Router registration
# ---------------------------------------------------------------------------
app.include_router(health.router)
app.include_router(chat.router)
