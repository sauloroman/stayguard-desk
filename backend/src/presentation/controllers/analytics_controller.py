"""Controller for ML evaluation experiments, representative test cases, and dataset info."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi.responses import FileResponse

from src.application.services.analytics_service import AnalyticsService
from src.config.envs import envs
from src.domain.errors.domain_errors import NotFoundDomainError, ValidationDomainError


class AnalyticsController:
    """Delegates HTTP actions exclusively to AnalyticsService."""

    def __init__(self, analytics_service: AnalyticsService) -> None:
        self._service = analytics_service

    def get_evaluation_report(self) -> dict[str, Any]:
        return self._service.get_evaluation_report()

    def get_representative_cases(self) -> dict[str, Any]:
        cases = self._service.get_representative_cases()
        return {"data": cases, "total": len(cases)}

    def get_dataset_summary(self) -> dict[str, Any]:
        return self._service.get_dataset_summary()

    @staticmethod
    def get_figure(filename: str) -> FileResponse:
        safe_name = Path(filename).name
        if safe_name != filename or not safe_name.endswith(".png"):
            raise ValidationDomainError("Invalid figure filename.")

        figure_path = envs.docs_path / "figures" / safe_name
        if not figure_path.exists():
            raise NotFoundDomainError(f"Figure '{safe_name}' not found.")

        return FileResponse(path=figure_path, media_type="image/png")
