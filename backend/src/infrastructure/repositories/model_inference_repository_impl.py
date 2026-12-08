"""Model inference repository implementation delegating to ModelInferenceDatasource."""

from __future__ import annotations

from typing import Any

from src.domain.datasources.model_inference_datasource import ModelInferenceDatasource
from src.domain.entities.booking import BookingInput
from src.domain.repositories.model_inference_repository import ModelInferenceRepository


class ModelInferenceRepositoryImpl(ModelInferenceRepository):
    """Concrete repository decoupling application use cases from ML datasource."""

    def __init__(self, datasource: ModelInferenceDatasource) -> None:
        self._datasource = datasource

    def predict(self, booking: BookingInput) -> dict[str, Any]:
        return self._datasource.predict(booking)

    def predict_batch(self, bookings: list[BookingInput]) -> list[dict[str, Any]]:
        return self._datasource.predict_batch(bookings)

    def get_evaluation_report(self) -> dict[str, Any]:
        return self._datasource.get_evaluation_report()

    def get_dataset_summary(self) -> dict[str, Any]:
        return self._datasource.get_dataset_summary()
