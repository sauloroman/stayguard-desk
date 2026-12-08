"""XGBoost + Baseline inference datasource with native TreeSHAP factor explanations."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import xgboost as xgb

from src.config.envs import envs
from src.domain.datasources.model_inference_datasource import ModelInferenceDatasource
from src.domain.entities.booking import BookingInput
from src.domain.entities.prediction import FeatureFactor, ModelOutcome, RiskLevel
from src.domain.errors.domain_errors import InfrastructureDomainError

CATEGORICAL_PREFIXES = (
    "hotel_",
    "arrival_date_month_",
    "meal_",
    "market_segment_",
    "distribution_channel_",
    "reserved_room_type_",
    "deposit_type_",
    "customer_type_",
)


def _classify_risk(probability: float) -> RiskLevel:
    if probability >= 0.65:
        return "Alto"
    if probability >= 0.35:
        return "Moderado"
    return "Bajo"


def _base_feature_name(transformed_name: str) -> str:
    for prefix in CATEGORICAL_PREFIXES:
        if transformed_name.startswith(prefix):
            return prefix[:-1]
    return transformed_name


class XGBoostInferenceDatasource(ModelInferenceDatasource):
    """Loads trained Phase 2 artifacts and performs real-time inference."""

    def __init__(
        self,
        artifacts_dir: Path | None = None,
        docs_dir: Path | None = None,
    ) -> None:
        self._artifacts_dir = artifacts_dir or envs.artifacts_path
        self._docs_dir = docs_dir or envs.docs_path
        self._preprocessor: Any = None
        self._xgb_model: Any = None
        self._baseline_model: Any = None
        self._feature_names_out: list[str] = []
        self._evaluation_report: dict[str, Any] | None = None
        self._dataset_summary: dict[str, Any] | None = None

    def load_artifacts(self) -> None:
        """Load joblib models and evaluation JSON reports into memory."""
        preprocessor_path = self._artifacts_dir / "preprocessor.joblib"
        xgb_path = self._artifacts_dir / "xgboost_tuned.joblib"
        baseline_path = self._artifacts_dir / "logistic_baseline.joblib"

        for path in (preprocessor_path, xgb_path, baseline_path):
            if not path.exists():
                raise InfrastructureDomainError(
                    f"Required ML artifact not found: {path}"
                )

        self._preprocessor = joblib.load(preprocessor_path)
        self._xgb_model = joblib.load(xgb_path)
        self._baseline_model = joblib.load(baseline_path)
        self._feature_names_out = list(self._preprocessor.get_feature_names_out())

    def _ensure_loaded(self) -> None:
        if self._xgb_model is None or self._preprocessor is None or self._baseline_model is None:
            self.load_artifacts()

    def _extract_top_factors_for_row(
        self, contribs_row: Any, raw_features: dict[str, Any], top_k: int = 6
    ) -> list[FeatureFactor]:
        """Aggregate TreeSHAP contributions for one row per input feature."""
        feature_contribs = contribs_row[:-1]

        grouped: dict[str, float] = defaultdict(float)
        for col_name, shap_val in zip(self._feature_names_out, feature_contribs):
            base_name = _base_feature_name(col_name)
            grouped[base_name] += float(shap_val)

        ranked = sorted(grouped.items(), key=lambda item: abs(item[1]), reverse=True)[:top_k]
        return [
            FeatureFactor(
                feature=feat,
                importance=round(score, 4),
                input_value=raw_features.get(feat),
            )
            for feat, score in ranked
        ]

    def predict_batch(self, bookings: list[BookingInput]) -> list[dict[str, Any]]:
        self._ensure_loaded()
        if not bookings:
            return []

        raw_list = [b.to_model_features() for b in bookings]
        ordered_cols = list(self._preprocessor.feature_names_in_)
        df_batch = pd.DataFrame(raw_list)[ordered_cols]
        X_proc = self._preprocessor.transform(df_batch)

        xgb_probs = self._xgb_model.predict_proba(X_proc)[:, 1]
        base_probs = self._baseline_model.predict_proba(X_proc)[:, 1]
        booster = self._xgb_model.get_booster()
        all_contribs = booster.predict(xgb.DMatrix(X_proc), pred_contribs=True)

        results: list[dict[str, Any]] = []
        for idx, raw_features in enumerate(raw_list):
            xgb_prob = float(xgb_probs[idx])
            base_prob = float(base_probs[idx])
            results.append(
                {
                    "booking_input": raw_features,
                    "xgboost_result": ModelOutcome(
                        model_name="XGBoost (Tuned)",
                        will_cancel=xgb_prob >= 0.5,
                        cancel_probability=round(xgb_prob, 4),
                        risk_level=_classify_risk(xgb_prob),
                    ),
                    "baseline_result": ModelOutcome(
                        model_name="Logistic Regression (Baseline)",
                        will_cancel=base_prob >= 0.5,
                        cancel_probability=round(base_prob, 4),
                        risk_level=_classify_risk(base_prob),
                    ),
                    "top_factors": self._extract_top_factors_for_row(
                        all_contribs[idx], raw_features
                    ),
                }
            )
        return results

    def predict(self, booking: BookingInput) -> dict[str, Any]:
        return self.predict_batch([booking])[0]

    def get_evaluation_report(self) -> dict[str, Any]:
        if self._evaluation_report is not None:
            return self._evaluation_report

        report_path = self._artifacts_dir / "evaluation_report.json"
        if not report_path.exists():
            raise InfrastructureDomainError(
                f"Evaluation report not found at {report_path}."
            )

        report = json.loads(report_path.read_text(encoding="utf-8"))
        val_path = self._docs_dir / "validation-comparison.json"
        if val_path.exists():
            report["validation_summary"] = json.loads(
                val_path.read_text(encoding="utf-8")
            )

        self._evaluation_report = report
        return report

    def get_dataset_summary(self) -> dict[str, Any]:
        if self._dataset_summary is not None:
            return self._dataset_summary

        eda_path = self._docs_dir / "eda-summary.json"
        cleaning_path = self._docs_dir / "cleaning-summary.json"
        split_path = self._docs_dir / "split-summary.json"

        summary: dict[str, Any] = {
            "name": "Hotel Booking Demand",
            "authors": "Nuno António, Ana de Almeida, Luís Nunes (2019)",
            "license": "CC BY 4.0",
            "doi": "https://doi.org/10.1016/j.dib.2018.11.126",
        }
        if eda_path.exists():
            summary["eda"] = json.loads(eda_path.read_text(encoding="utf-8"))
        if cleaning_path.exists():
            summary["cleaning"] = json.loads(cleaning_path.read_text(encoding="utf-8"))
        if split_path.exists():
            summary["splits"] = json.loads(split_path.read_text(encoding="utf-8"))

        self._dataset_summary = summary
        return summary
