"""Dependency injection composition root wiring Infrastructure -> UseCases -> Services."""

from __future__ import annotations

from src.application.services.analytics_service import AnalyticsService
from src.application.services.prediction_service import PredictionService
from src.application.use_cases.analytics.analytics_use_cases import (
    GetDatasetSummaryUseCase,
    GetEvaluationReportUseCase,
    GetRepresentativeCasesUseCase,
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
from src.infrastructure.datasources.mongo_prediction_datasource import (
    MongoPredictionDatasource,
)
from src.infrastructure.datasources.xgboost_inference_datasource import (
    XGBoostInferenceDatasource,
)
from src.infrastructure.repositories.model_inference_repository_impl import (
    ModelInferenceRepositoryImpl,
)
from src.infrastructure.repositories.prediction_repository_impl import (
    PredictionRepositoryImpl,
)


class AppContainer:
    """Holds singleton datasources, repositories, use cases, and services."""

    def __init__(self) -> None:
        self.mongo_prediction_datasource = MongoPredictionDatasource()
        self.xgboost_datasource = XGBoostInferenceDatasource()

        self.prediction_repository = PredictionRepositoryImpl(
            self.mongo_prediction_datasource
        )
        self.model_repository = ModelInferenceRepositoryImpl(
            self.xgboost_datasource
        )

        self.prediction_service = PredictionService(
            create_prediction_use_case=CreatePredictionUseCase(
                self.prediction_repository, self.model_repository
            ),
            list_predictions_use_case=ListPredictionsUseCase(
                self.prediction_repository
            ),
            get_prediction_by_id_use_case=GetPredictionByIdUseCase(
                self.prediction_repository
            ),
            update_prediction_use_case=UpdatePredictionUseCase(
                self.prediction_repository
            ),
            delete_prediction_use_case=DeletePredictionUseCase(
                self.prediction_repository
            ),
            get_operational_summary_use_case=GetOperationalSummaryUseCase(
                self.prediction_repository
            ),
            batch_predict_use_case=BatchPredictUseCase(
                self.prediction_repository, self.model_repository
            ),
        )

        self.analytics_service = AnalyticsService(
            get_evaluation_report_use_case=GetEvaluationReportUseCase(
                self.model_repository
            ),
            get_representative_cases_use_case=GetRepresentativeCasesUseCase(
                self.model_repository
            ),
            get_dataset_summary_use_case=GetDatasetSummaryUseCase(
                self.model_repository
            ),
        )


container = AppContainer()
