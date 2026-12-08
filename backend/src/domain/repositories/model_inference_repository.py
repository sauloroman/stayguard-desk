"""ML model inference repository contract."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from src.domain.entities.booking import BookingInput


class ModelInferenceRepository(ABC):
    """Abstract repository decoupling application layer from ML datasource."""

    @abstractmethod
    def predict(self, booking: BookingInput) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def predict_batch(self, bookings: list[BookingInput]) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def get_evaluation_report(self) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def get_dataset_summary(self) -> dict[str, Any]:
        raise NotImplementedError
