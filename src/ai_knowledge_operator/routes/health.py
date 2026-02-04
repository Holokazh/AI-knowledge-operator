"""Health-check endpoint — used by orchestrators and load balancers."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ai_knowledge_operator import __version__
from ai_knowledge_operator.config import Settings, get_settings

router = APIRouter()


class HealthResponse(BaseModel):
    """Structured response schema for the health endpoint."""

    status: str
    version: str
    environment: str


@router.get("/health", response_model=HealthResponse)
async def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Return application status, version, and active environment."""
    return HealthResponse(
        status="ok",
        version=__version__,
        environment=settings.app_env,
    )
