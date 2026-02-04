"""FastAPI application factory and entry point."""

from fastapi import FastAPI

from ai_knowledge_operator import __version__
from ai_knowledge_operator.routes import health

app = FastAPI(
    title="AI Knowledge Operator",
    description="Modular AI system: LLM · RAG · Agents · MCP",
    version=__version__,
)

# ---------------------------------------------------------------------------
# Router registration
# ---------------------------------------------------------------------------
app.include_router(health.router)
