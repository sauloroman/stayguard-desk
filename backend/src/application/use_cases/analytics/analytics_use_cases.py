"""Use cases for ML evaluation metrics, representative cases, and dataset metadata."""

from __future__ import annotations

from typing import Any

from src.domain.repositories.model_inference_repository import ModelInferenceRepository


class GetEvaluationReportUseCase:
    """Return test/validation model comparison, confusion matrices, and feature importances."""

    def __init__(self, model_repository: ModelInferenceRepository) -> None:
        self._model_repo = model_repository

    def execute(self) -> dict[str, Any]:
        return self._model_repo.get_evaluation_report()


class GetRepresentativeCasesUseCase:
    """Return the pre-evaluated representative & boundary test cases."""

    def __init__(self, model_repository: ModelInferenceRepository) -> None:
        self._model_repo = model_repository

    def execute(self) -> list[dict[str, Any]]:
        report = self._model_repo.get_evaluation_report()
        return list(report.get("representative_cases", []))


class GetDatasetSummaryUseCase:
    """Return dataset provenance, EDA, cleaning traceability, and split counts."""

    def __init__(self, model_repository: ModelInferenceRepository) -> None:
        self._model_repo = model_repository

    def execute(self) -> dict[str, Any]:
        return self._model_repo.get_dataset_summary()
