"""API v1 router configuration"""

from fastapi import APIRouter

from app.api.v1.endpoints import transcription, analysis, export

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(
    transcription.router,
    prefix="/transcriptions",
    tags=["transcriptions"],
)

api_router.include_router(
    analysis.router,
    prefix="/analysis",
    tags=["analysis"],
)

api_router.include_router(
    export.router,
    prefix="/export",
    tags=["export"],
)