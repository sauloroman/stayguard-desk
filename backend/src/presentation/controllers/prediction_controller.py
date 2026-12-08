"""Controller for booking cancellation predictions and history."""

from __future__ import annotations

from typing import Any

from src.application.dtos.prediction_dto import (
    BatchPredictionDto,
    CreatePredictionDto,
    UpdatePredictionDto,
    serialize_prediction_record,
)
from src.application.services.prediction_service import PredictionService
from src.presentation.validators.query_validator import (
    ALLOWED_PREDICTION_FIELDS,
    QueryValidator,
)


class PredictionController:
    """Delegates HTTP actions exclusively to PredictionService."""

    def __init__(self, prediction_service: PredictionService) -> None:
        self._service = prediction_service

    async def create_prediction(self, dto: CreatePredictionDto) -> dict[str, Any]:
        record = await self._service.predict(dto)
        return serialize_prediction_record(record)

    async def list_predictions(
        self,
        *,
        filters: str | None = None,
        columns: str | None = None,
        sort: str | None = None,
        page: int = 1,
        limit: int = 20,
    ) -> dict[str, Any]:
        options = QueryValidator.parse(
            allowed_fields=ALLOWED_PREDICTION_FIELDS,
            filters=filters,
            columns=columns,
            sort=sort,
            page=page,
            limit=limit,
        )
        result = await self._service.list_predictions(options)
        return {
            "data": result.data,
            "total": result.total,
            "page": result.page,
            "limit": result.limit,
            "totalPages": result.total_pages,
        }

    async def get_prediction_by_id(self, record_id: str) -> dict[str, Any]:
        record = await self._service.get_by_id(record_id)
        return serialize_prediction_record(record)

    async def update_prediction(
        self, record_id: str, dto: UpdatePredictionDto
    ) -> dict[str, Any]:
        record = await self._service.update_by_id(record_id, dto)
        return serialize_prediction_record(record)

    async def delete_prediction(self, record_id: str) -> dict[str, str]:
        await self._service.delete_by_id(record_id)
        return {"message": "Reserva eliminada correctamente."}

    async def get_operational_summary(self) -> dict[str, Any]:
        return await self._service.get_operational_summary()

    async def batch_predict(self, dto: BatchPredictionDto) -> dict[str, Any]:
        result = await self._service.batch_predict(dto)
        return {
            "total_evaluated": result["total_evaluated"],
            "saved_count": result["saved_count"],
            "high_risk_count": result["high_risk_count"],
            "moderate_risk_count": result["moderate_risk_count"],
            "low_risk_count": result["low_risk_count"],
            "expected_arrivals": result["expected_arrivals"],
            "items": [serialize_prediction_record(r) for r in result["records"]],
        }
