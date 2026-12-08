"""Mapper between MongoDB documents and PredictionRecord domain entities."""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
from typing import Any

from src.domain.entities.prediction import (
    FeatureFactor,
    ModelOutcome,
    PredictionRecord,
)


class PredictionMapper:
    """Converts PredictionRecord entities to/from MongoDB documents."""

    @staticmethod
    def to_document(record: PredictionRecord) -> dict[str, Any]:
        return {
            "booking_label": record.booking_label,
            "booking_input": dict(record.booking_input),
            "xgboost_result": asdict(record.xgboost_result),
            "baseline_result": asdict(record.baseline_result),
            "top_factors": [asdict(factor) for factor in record.top_factors],
            "actual_outcome": record.actual_outcome,
            "notes": record.notes,
            "check_in_date": record.check_in_date,
            "check_out_date": record.check_out_date,
            "estimated_revenue": record.estimated_revenue,
            "recommended_action": record.recommended_action,
            "created_at": record.created_at,
        }

    @staticmethod
    def to_entity(doc: dict[str, Any]) -> PredictionRecord:
        xgb_raw = doc["xgboost_result"]
        base_raw = doc["baseline_result"]
        factors_raw = doc.get("top_factors", [])

        created_at = doc.get("created_at")
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        elif created_at is None:
            created_at = datetime.now(timezone.utc)

        return PredictionRecord(
            id=str(doc["_id"]) if "_id" in doc else doc.get("id"),
            booking_label=doc["booking_label"],
            booking_input=doc["booking_input"],
            xgboost_result=ModelOutcome(**xgb_raw),
            baseline_result=ModelOutcome(**base_raw),
            top_factors=[FeatureFactor(**item) for item in factors_raw],
            actual_outcome=doc.get("actual_outcome", "pending"),
            notes=doc.get("notes", ""),
            check_in_date=doc.get("check_in_date"),
            check_out_date=doc.get("check_out_date"),
            estimated_revenue=float(doc.get("estimated_revenue", 0.0)),
            recommended_action=doc.get("recommended_action", ""),
            created_at=created_at,
        )

    @staticmethod
    def to_projected_dict(doc: dict[str, Any]) -> dict[str, Any]:
        """Serialize a possibly projected MongoDB document without leaking _id."""
        mapped: dict[str, Any] = {}
        if "_id" in doc:
            mapped["id"] = str(doc["_id"])

        for key, value in doc.items():
            if key == "_id":
                continue
            if isinstance(value, datetime):
                mapped[key] = value.isoformat()
            else:
                mapped[key] = value
        return mapped
