"""FastAPI routes for /api/predictions."""

from __future__ import annotations

from fastapi import APIRouter, Query, status

from src.application.dtos.prediction_dto import (
    BatchPredictionDto,
    CreatePredictionDto,
    UpdatePredictionDto,
)
from src.presentation.controllers.prediction_controller import PredictionController
from src.presentation.dependencies import container


def create_prediction_router() -> APIRouter:
    router = APIRouter(prefix="/api/predictions", tags=["Predictions"])
    controller = PredictionController(container.prediction_service)

    @router.get("")
    async def list_predictions(
        filters: str | None = Query(default=None),
        columns: str | None = Query(default=None),
        sort: str | None = Query(default=None),
        page: int = Query(default=1),
        limit: int = Query(default=20),
    ):
        return await controller.list_predictions(
            filters=filters,
            columns=columns,
            sort=sort,
            page=page,
            limit=limit,
        )

    @router.get("/summary")
    async def get_operational_summary():
        return await controller.get_operational_summary()

    @router.get("/{record_id}")
    async def get_prediction_by_id(record_id: str):
        return await controller.get_prediction_by_id(record_id)

    @router.post("", status_code=status.HTTP_201_CREATED)
    async def create_prediction(payload: CreatePredictionDto):
        return await controller.create_prediction(payload)

    @router.post("/batch")
    async def batch_predict(payload: BatchPredictionDto):
        return await controller.batch_predict(payload)

    @router.patch("/{record_id}")
    async def update_prediction(record_id: str, payload: UpdatePredictionDto):
        return await controller.update_prediction(record_id, payload)

    @router.delete("/{record_id}")
    async def delete_prediction(record_id: str):
        return await controller.delete_prediction(record_id)

    return router
