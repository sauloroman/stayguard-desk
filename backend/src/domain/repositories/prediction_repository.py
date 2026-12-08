"""Prediction repository contract."""

from __future__ import annotations

from abc import abstractmethod
from typing import Any

from src.domain.entities.prediction import PredictionRecord
from src.domain.repositories.base_repository import BaseRepository


class PredictionRepository(BaseRepository[PredictionRecord]):
    """Abstract repository for persisted booking cancellation predictions."""

    @abstractmethod
    async def get_operational_summary(self) -> dict[str, Any]:
        raise NotImplementedError
