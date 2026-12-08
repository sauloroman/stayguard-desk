"""Translate domain QueryOptions into safe MongoDB filter, projection, sort, and pagination."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from bson import ObjectId

from src.domain.errors.domain_errors import ValidationDomainError
from src.domain.interfaces.query_options import ALLOWED_FILTER_OPERATORS, QueryOptions

DEFAULT_PAGE = 1
DEFAULT_LIMIT = 20
MAX_LIMIT = 100


@dataclass(frozen=True)
class MongoQueryPlan:
    filter_doc: dict[str, Any]
    projection: dict[str, int] | None
    sort_spec: list[tuple[str, int]]
    skip: int
    limit: int
    page: int


class MongoQueryMapper:
    """Generic mapper mirroring BiblioCloud's MongoQueryMapper."""

    @staticmethod
    def _map_field_name(field: str, field_map: dict[str, str] | None = None) -> str:
        if field == "id":
            return "_id"
        if field_map and field in field_map:
            return field_map[field]
        return field

    @staticmethod
    def _coerce_value(mongo_field: str, value: Any) -> Any:
        if mongo_field == "_id" and isinstance(value, str):
            if not ObjectId.is_valid(value):
                raise ValidationDomainError(f"Invalid id format: '{value}'.")
            return ObjectId(value)
        return value

    @classmethod
    def _build_field_filter(cls, mongo_field: str, raw_value: Any) -> Any:
        if isinstance(raw_value, dict):
            mongo_ops: dict[str, Any] = {}
            for op, op_val in raw_value.items():
                if op.startswith("$"):
                    raise ValidationDomainError(f"Forbidden operator '{op}'.")
                if op not in ALLOWED_FILTER_OPERATORS:
                    raise ValidationDomainError(f"Unsupported filter operator '{op}'.")

                if op == "contains":
                    escaped = re.escape(str(op_val))
                    mongo_ops["$regex"] = escaped
                    mongo_ops["$options"] = "i"
                elif op in ("in", "nin"):
                    if not isinstance(op_val, list):
                        raise ValidationDomainError(f"Operator '{op}' requires a list value.")
                    mongo_ops[f"${op}"] = [cls._coerce_value(mongo_field, v) for v in op_val]
                else:
                    mongo_ops[f"${op}"] = cls._coerce_value(mongo_field, op_val)

            if not mongo_ops:
                raise ValidationDomainError(f"Empty operator object for field '{mongo_field}'.")
            return mongo_ops

        return cls._coerce_value(mongo_field, raw_value)

    @classmethod
    def to_mongo_query(
        cls,
        options: QueryOptions | None = None,
        field_map: dict[str, str] | None = None,
    ) -> MongoQueryPlan:
        opts = options or QueryOptions()

        filter_doc: dict[str, Any] = {}
        for raw_field, raw_val in opts.filters.items():
            if raw_field.startswith("$"):
                raise ValidationDomainError(f"Forbidden filter key '{raw_field}'.")
            mongo_field = cls._map_field_name(raw_field, field_map)
            filter_doc[mongo_field] = cls._build_field_filter(mongo_field, raw_val)

        projection: dict[str, int] | None = None
        if opts.columns:
            projection = {}
            include_id = False
            for col in opts.columns:
                if col == "id":
                    include_id = True
                    continue
                mongo_field = cls._map_field_name(col, field_map)
                projection[mongo_field] = 1
            if not include_id:
                projection["_id"] = 0

        sort_spec: list[tuple[str, int]] = []
        for sort_opt in opts.sort:
            mongo_field = cls._map_field_name(sort_opt.field, field_map)
            direction = 1 if sort_opt.direction == "asc" else -1
            sort_spec.append((mongo_field, direction))
        if not sort_spec:
            sort_spec = [("created_at", -1)]

        page = max(DEFAULT_PAGE, opts.pagination.page)
        limit = min(MAX_LIMIT, max(1, opts.pagination.limit or DEFAULT_LIMIT))
        skip = (page - 1) * limit

        return MongoQueryPlan(
            filter_doc=filter_doc,
            projection=projection,
            sort_spec=sort_spec,
            skip=skip,
            limit=limit,
            page=page,
        )
