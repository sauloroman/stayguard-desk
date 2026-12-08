"""Application service injecting analytics use cases (BiblioCloud pattern)."""

from __future__ import annotations

from typing import Any

from src.application.use_cases.analytics.analytics_use_cases import (
    GetDatasetSummaryUseCase,
    GetEvaluationReportUseCase,
    GetRepresentativeCasesUseCase,
)


class AnalyticsService:
    """Facade service receiving analytics use cases via dependency injection."""

    def __init__(
        self,
        get_evaluation_report_use_case: GetEvaluationReportUseCase,
        get_representative_cases_use_case: GetRepresentativeCasesUseCase,
        get_dataset_summary_use_case: GetDatasetSummaryUseCase,
    ) -> None:
        self._get_evaluation_report = get_evaluation_report_use_case
        self._get_representative_cases = get_representative_cases_use_case
        self._get_dataset_summary = get_dataset_summary_use_case

    def get_evaluation_report(self) -> dict[str, Any]:
        return self._get_evaluation_report.execute()

    def get_representative_cases(self) -> list[dict[str, Any]]:
        return self._get_representative_cases.execute()

    def get_dataset_summary(self) -> dict[str, Any]:
        return self._get_dataset_summary.execute()
