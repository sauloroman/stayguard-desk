"""Prediction domain entities."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

RiskLevel = Literal["Bajo", "Moderado", "Alto"]
ActualOutcome = Literal["pending", "checked_in", "canceled"]


@dataclass
class ModelOutcome:
    model_name: str
    will_cancel: bool
    cancel_probability: float
    risk_level: RiskLevel


@dataclass
class FeatureFactor:
    feature: str
    importance: float
    input_value: Any


@dataclass
class PredictionRecord:
    """Persisted hotel reservation + cancellation risk evaluation in MongoDB Atlas."""

    booking_label: str
    booking_input: dict[str, Any]
    xgboost_result: ModelOutcome
    baseline_result: ModelOutcome
    top_factors: list[FeatureFactor] = field(default_factory=list)
    actual_outcome: ActualOutcome = "pending"
    notes: str = ""
    check_in_date: str | None = None
    check_out_date: str | None = None
    estimated_revenue: float = 0.0
    recommended_action: str = ""
    id: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
