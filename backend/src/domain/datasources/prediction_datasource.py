"""Prediction datasource contract mirroring BiblioCloud entity datasources."""

from __future__ import annotations

from abc import abstractmethod
from typing import Any

from src.domain.datasources.base_datasource import BaseDatasource
from src.domain.entities.prediction import PredictionRecord


class PredictionDatasource(BaseDatasource[PredictionRecord]):
    """Abstract datasource for persisted booking cancellation predictions."""

    @abstractmethod
    async def get_operational_summary(self) -> dict[str, Any]:
        raise NotImplementedError
