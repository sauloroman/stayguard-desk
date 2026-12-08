"""Prediction repository implementation delegating to PredictionDatasource."""

from __future__ import annotations

from typing import Any

from src.domain.datasources.prediction_datasource import PredictionDatasource
from src.domain.entities.prediction import PredictionRecord
from src.domain.interfaces.query_options import PaginatedResult, QueryOptions
from src.domain.repositories.prediction_repository import PredictionRepository


class PredictionRepositoryImpl(PredictionRepository):
    """Concrete repository mirroring BiblioCloud's *.repository.impl.ts."""

    def __init__(self, datasource: PredictionDatasource) -> None:
        self._datasource = datasource

    async def create(self, entity: PredictionRecord) -> PredictionRecord:
        return await self._datasource.create(entity)

    async def find_many(
        self, options: QueryOptions | None = None
    ) -> PaginatedResult[dict[str, Any]]:
        return await self._datasource.find_many(options)

    async def find_by_id(self, entity_id: str) -> PredictionRecord | None:
        return await self._datasource.find_by_id(entity_id)

    async def update_by_id(
        self, entity_id: str, updates: dict[str, Any]
    ) -> PredictionRecord | None:
        return await self._datasource.update_by_id(entity_id, updates)

    async def delete_by_id(self, entity_id: str) -> bool:
        return await self._datasource.delete_by_id(entity_id)

    async def get_operational_summary(self) -> dict[str, Any]:
        return await self._datasource.get_operational_summary()
