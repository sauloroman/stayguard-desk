"""FastAPI routes for ML experiments, representative cases, dataset metadata, and figures."""

from __future__ import annotations

from fastapi import APIRouter

from src.presentation.controllers.analytics_controller import AnalyticsController
from src.presentation.dependencies import container


def create_analytics_router() -> APIRouter:
    router = APIRouter(prefix="/api", tags=["Analytics & ML"])
    controller = AnalyticsController(container.analytics_service)

    @router.get("/experiments")
    def get_experiments():
        return controller.get_evaluation_report()

    @router.get("/test-cases")
    def get_test_cases():
        return controller.get_representative_cases()

    @router.get("/dataset")
    def get_dataset_summary():
        return controller.get_dataset_summary()

    @router.get("/figures/{filename}")
    def get_figure(filename: str):
        return controller.get_figure(filename)

    return router
