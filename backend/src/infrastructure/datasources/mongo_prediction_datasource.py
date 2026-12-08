"""MongoDB Atlas implementation of PredictionDatasource."""

from __future__ import annotations

import math
from typing import Any

from bson import ObjectId
from pymongo import ReturnDocument

from src.domain.datasources.prediction_datasource import PredictionDatasource
from src.domain.entities.prediction import PredictionRecord
from src.domain.errors.domain_errors import ValidationDomainError
from src.domain.interfaces.query_options import PaginatedResult, QueryOptions
from src.infrastructure.database.mongodb.mongo_database import MongoDatabase
from src.infrastructure.mappers.mongo_query_mapper import MongoQueryMapper
from src.infrastructure.mappers.prediction_mapper import PredictionMapper

COLLECTION_NAME = "predictions"

PREDICTION_FIELD_MAP: dict[str, str] = {
    "risk_level": "xgboost_result.risk_level",
    "will_cancel": "xgboost_result.will_cancel",
    "cancel_probability": "xgboost_result.cancel_probability",
    "hotel": "booking_input.hotel",
    "deposit_type": "booking_input.deposit_type",
    "market_segment": "booking_input.market_segment",
    "lead_time": "booking_input.lead_time",
}


class MongoPredictionDatasource(PredictionDatasource):
    """Concrete MongoDB Atlas datasource for booking predictions."""

    @staticmethod
    def _collection():
        return MongoDatabase.get_database()[COLLECTION_NAME]

    @staticmethod
    def _parse_object_id(entity_id: str) -> ObjectId:
        if not ObjectId.is_valid(entity_id):
            raise ValidationDomainError(f"Invalid prediction id: '{entity_id}'.")
        return ObjectId(entity_id)

    async def create(self, entity: PredictionRecord) -> PredictionRecord:
        doc = PredictionMapper.to_document(entity)
        result = await self._collection().insert_one(doc)
        doc["_id"] = result.inserted_id
        return PredictionMapper.to_entity(doc)

    async def find_many(
        self, options: QueryOptions | None = None
    ) -> PaginatedResult[dict[str, Any]]:
        plan = MongoQueryMapper.to_mongo_query(options, field_map=PREDICTION_FIELD_MAP)
        collection = self._collection()

        total = await collection.count_documents(plan.filter_doc)
        cursor = collection.find(plan.filter_doc, plan.projection)
        if plan.sort_spec:
            cursor = cursor.sort(plan.sort_spec)
        cursor = cursor.skip(plan.skip).limit(plan.limit)

        raw_docs = await cursor.to_list(length=plan.limit)
        data = [PredictionMapper.to_projected_dict(doc) for doc in raw_docs]
        total_pages = math.ceil(total / plan.limit) if total > 0 else 1

        return PaginatedResult(
            data=data,
            total=total,
            page=plan.page,
            limit=plan.limit,
            total_pages=total_pages,
        )

    async def find_by_id(self, entity_id: str) -> PredictionRecord | None:
        oid = self._parse_object_id(entity_id)
        doc = await self._collection().find_one({"_id": oid})
        return PredictionMapper.to_entity(doc) if doc else None

    async def update_by_id(
        self, entity_id: str, updates: dict[str, Any]
    ) -> PredictionRecord | None:
        oid = self._parse_object_id(entity_id)
        if not updates:
            return await self.find_by_id(entity_id)

        updated_doc = await self._collection().find_one_and_update(
            {"_id": oid},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
        return PredictionMapper.to_entity(updated_doc) if updated_doc else None

    async def delete_by_id(self, entity_id: str) -> bool:
        oid = self._parse_object_id(entity_id)
        result = await self._collection().delete_one({"_id": oid})
        return result.deleted_count > 0

    async def get_operational_summary(self) -> dict[str, Any]:
        pipeline = [
            {
                "$group": {
                    "_id": None,
                    "total_reservations": {"$sum": 1},
                    "pending_count": {
                        "$sum": {"$cond": [{"$eq": ["$actual_outcome", "pending"]}, 1, 0]}
                    },
                    "checked_in_count": {
                        "$sum": {
                            "$cond": [{"$eq": ["$actual_outcome", "checked_in"]}, 1, 0]
                        }
                    },
                    "canceled_count": {
                        "$sum": {"$cond": [{"$eq": ["$actual_outcome", "canceled"]}, 1, 0]}
                    },
                    "high_risk_pending_count": {
                        "$sum": {
                            "$cond": [
                                {
                                    "$and": [
                                        {"$eq": ["$actual_outcome", "pending"]},
                                        {"$eq": ["$xgboost_result.risk_level", "Alto"]},
                                    ]
                                },
                                1,
                                0,
                            ]
                        }
                    },
                    "active_projected_revenue": {
                        "$sum": {
                            "$cond": [
                                {"$ne": ["$actual_outcome", "canceled"]},
                                {"$ifNull": ["$estimated_revenue", 0]},
                                0,
                            ]
                        }
                    },
                    "revenue_at_risk": {
                        "$sum": {
                            "$cond": [
                                {
                                    "$and": [
                                        {"$eq": ["$actual_outcome", "pending"]},
                                        {
                                            "$in": [
                                                "$xgboost_result.risk_level",
                                                ["Alto", "Moderado"],
                                            ]
                                        },
                                    ]
                                },
                                {"$ifNull": ["$estimated_revenue", 0]},
                                0,
                            ]
                        }
                    },
                    "expected_arrivals": {
                        "$sum": {
                            "$cond": [
                                {"$eq": ["$actual_outcome", "pending"]},
                                {
                                    "$subtract": [
                                        1,
                                        {"$ifNull": ["$xgboost_result.cancel_probability", 0]},
                                    ]
                                },
                                0,
                            ]
                        }
                    },
                    "expected_confirmed_revenue": {
                        "$sum": {
                            "$switch": {
                                "branches": [
                                    {
                                        "case": {"$eq": ["$actual_outcome", "checked_in"]},
                                        "then": {"$ifNull": ["$estimated_revenue", 0]},
                                    },
                                    {
                                        "case": {"$eq": ["$actual_outcome", "pending"]},
                                        "then": {
                                            "$multiply": [
                                                {"$ifNull": ["$estimated_revenue", 0]},
                                                {
                                                    "$subtract": [
                                                        1,
                                                        {
                                                            "$ifNull": [
                                                                "$xgboost_result.cancel_probability",
                                                                0,
                                                            ]
                                                        },
                                                    ]
                                                },
                                            ]
                                        },
                                    },
                                ],
                                "default": 0,
                            }
                        }
                    },
                    "live_tn": {
                        "$sum": {
                            "$cond": [
                                {
                                    "$and": [
                                        {"$eq": ["$actual_outcome", "checked_in"]},
                                        {"$eq": ["$xgboost_result.will_cancel", False]},
                                    ]
                                },
                                1,
                                0,
                            ]
                        }
                    },
                    "live_fp": {
                        "$sum": {
                            "$cond": [
                                {
                                    "$and": [
                                        {"$eq": ["$actual_outcome", "checked_in"]},
                                        {"$eq": ["$xgboost_result.will_cancel", True]},
                                    ]
                                },
                                1,
                                0,
                            ]
                        }
                    },
                    "live_fn": {
                        "$sum": {
                            "$cond": [
                                {
                                    "$and": [
                                        {"$eq": ["$actual_outcome", "canceled"]},
                                        {"$eq": ["$xgboost_result.will_cancel", False]},
                                    ]
                                },
                                1,
                                0,
                            ]
                        }
                    },
                    "live_tp": {
                        "$sum": {
                            "$cond": [
                                {
                                    "$and": [
                                        {"$eq": ["$actual_outcome", "canceled"]},
                                        {"$eq": ["$xgboost_result.will_cancel", True]},
                                    ]
                                },
                                1,
                                0,
                            ]
                        }
                    },
                }
            }
        ]
        docs = await self._collection().aggregate(pipeline).to_list(length=1)
        if not docs:
            return {
                "total_reservations": 0,
                "pending_count": 0,
                "checked_in_count": 0,
                "canceled_count": 0,
                "high_risk_pending_count": 0,
                "active_projected_revenue": 0.0,
                "revenue_at_risk": 0.0,
                "expected_arrivals": 0.0,
                "expected_cancellations": 0.0,
                "expected_confirmed_revenue": 0.0,
                "live_feedback": {
                    "closed_count": 0,
                    "correct_count": 0,
                    "accuracy": None,
                    "confusion_matrix": {"tn": 0, "fp": 0, "fn": 0, "tp": 0},
                },
            }

        row = docs[0]
        pending_count = int(row.get("pending_count", 0))
        expected_arrivals = round(float(row.get("expected_arrivals", 0.0)), 1)
        expected_cancellations = round(max(0.0, pending_count - expected_arrivals), 1)

        live_tn = int(row.get("live_tn", 0))
        live_fp = int(row.get("live_fp", 0))
        live_fn = int(row.get("live_fn", 0))
        live_tp = int(row.get("live_tp", 0))
        closed_count = live_tn + live_fp + live_fn + live_tp
        correct_count = live_tn + live_tp

        return {
            "total_reservations": int(row.get("total_reservations", 0)),
            "pending_count": pending_count,
            "checked_in_count": int(row.get("checked_in_count", 0)),
            "canceled_count": int(row.get("canceled_count", 0)),
            "high_risk_pending_count": int(row.get("high_risk_pending_count", 0)),
            "active_projected_revenue": round(
                float(row.get("active_projected_revenue", 0.0)), 2
            ),
            "revenue_at_risk": round(float(row.get("revenue_at_risk", 0.0)), 2),
            "expected_arrivals": expected_arrivals,
            "expected_cancellations": expected_cancellations,
            "expected_confirmed_revenue": round(
                float(row.get("expected_confirmed_revenue", 0.0)), 2
            ),
            "live_feedback": {
                "closed_count": closed_count,
                "correct_count": correct_count,
                "accuracy": round(correct_count / closed_count, 4)
                if closed_count > 0
                else None,
                "confusion_matrix": {
                    "tn": live_tn,
                    "fp": live_fp,
                    "fn": live_fn,
                    "tp": live_tp,
                },
            },
        }
