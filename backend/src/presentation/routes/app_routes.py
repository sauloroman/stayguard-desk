"""Root API router assembling health and domain modules."""

from __future__ import annotations

from fastapi import APIRouter

from src.infrastructure.database.mongodb.mongo_database import MongoDatabase
from src.presentation.routes.analytics_routes import create_analytics_router
from src.presentation.routes.prediction_routes import create_prediction_router


def create_app_router() -> APIRouter:
    router = APIRouter()

    @router.get("/api/health", tags=["Health"])
    async def health_check():
        return {
            "status": "ok",
            "service": "stayguard-ai-backend",
            "databaseConnected": MongoDatabase.is_connected(),
        }

    router.include_router(create_prediction_router())
    router.include_router(create_analytics_router())
    return router
