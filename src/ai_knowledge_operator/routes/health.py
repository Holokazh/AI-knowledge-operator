"""Health-check endpoint — used by orchestrators and load balancers."""

from fastapi import APIRouter
from pydantic import BaseModel

from ai_knowledge_operator import __version__

router = APIRouter()


class HealthResponse(BaseModel):
    """Structured response schema for the health endpoint."""

    status: str
    version: str


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Return application status and version."""
    return HealthResponse(status="ok", version=__version__)
