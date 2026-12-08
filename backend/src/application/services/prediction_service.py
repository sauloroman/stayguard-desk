"""Application service injecting prediction use cases (BiblioCloud pattern)."""

from __future__ import annotations

from typing import Any

from src.application.dtos.prediction_dto import (
    BatchPredictionDto,
    CreatePredictionDto,
    UpdatePredictionDto,
)
from src.application.use_cases.predictions.prediction_use_cases import (
    BatchPredictUseCase,
    CreatePredictionUseCase,
    DeletePredictionUseCase,
    GetOperationalSummaryUseCase,
    GetPredictionByIdUseCase,
    ListPredictionsUseCase,
    UpdatePredictionUseCase,
)
from src.domain.entities.prediction import PredictionRecord
from src.domain.interfaces.query_options import PaginatedResult, QueryOptions


class PredictionService:
    """Facade service receiving prediction use cases via dependency injection."""

    def __init__(
        self,
        create_prediction_use_case: CreatePredictionUseCase,
        list_predictions_use_case: ListPredictionsUseCase,
        get_prediction_by_id_use_case: GetPredictionByIdUseCase,
        update_prediction_use_case: UpdatePredictionUseCase,
        delete_prediction_use_case: DeletePredictionUseCase,
        get_operational_summary_use_case: GetOperationalSummaryUseCase,
        batch_predict_use_case: BatchPredictUseCase,
    ) -> None:
        self._create_prediction = create_prediction_use_case
        self._list_predictions = list_predictions_use_case
        self._get_prediction_by_id = get_prediction_by_id_use_case
        self._update_prediction = update_prediction_use_case
        self._delete_prediction = delete_prediction_use_case
        self._get_operational_summary = get_operational_summary_use_case
        self._batch_predict = batch_predict_use_case

    async def predict(self, dto: CreatePredictionDto) -> PredictionRecord:
        return await self._create_prediction.execute(dto)

    async def list_predictions(
        self, options: QueryOptions | None = None
    ) -> PaginatedResult[dict[str, Any]]:
        return await self._list_predictions.execute(options)

    async def get_by_id(self, record_id: str) -> PredictionRecord:
        return await self._get_prediction_by_id.execute(record_id)

    async def update_by_id(
        self, record_id: str, dto: UpdatePredictionDto
    ) -> PredictionRecord:
        return await self._update_prediction.execute(record_id, dto)

    async def delete_by_id(self, record_id: str) -> None:
        await self._delete_prediction.execute(record_id)

    async def get_operational_summary(self) -> dict[str, Any]:
        return await self._get_operational_summary.execute()

    async def batch_predict(self, dto: BatchPredictionDto) -> dict[str, Any]:
        return await self._batch_predict.execute(dto)
