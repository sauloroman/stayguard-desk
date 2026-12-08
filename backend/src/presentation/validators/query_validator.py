"""Dynamic query parameter validator with allowlist mirroring BiblioCloud."""

from __future__ import annotations

import json
from typing import Any, FrozenSet

from src.domain.errors.domain_errors import ValidationDomainError
from src.domain.interfaces.query_options import (
    ALLOWED_FILTER_OPERATORS,
    PaginationOption,
    QueryOptions,
    SortOption,
)

ALLOWED_PREDICTION_FIELDS: FrozenSet[str] = frozenset(
    {
        "id",
        "booking_label",
        "booking_input",
        "xgboost_result",
        "baseline_result",
        "top_factors",
        "actual_outcome",
        "notes",
        "check_in_date",
        "check_out_date",
        "estimated_revenue",
        "recommended_action",
        "created_at",
        "risk_level",
        "will_cancel",
        "cancel_probability",
        "hotel",
        "deposit_type",
        "market_segment",
        "lead_time",
    }
)


class QueryValidator:
    """Validates and builds QueryOptions from HTTP query strings."""

    @staticmethod
    def _validate_filter_value(field: str, value: Any) -> None:
        if isinstance(value, dict):
            if not value:
                raise ValidationDomainError(
                    f"Filter object for '{field}' cannot be empty."
                )
            for op in value:
                if op.startswith("$"):
                    raise ValidationDomainError(f"Forbidden filter operator '{op}'.")
                if op not in ALLOWED_FILTER_OPERATORS:
                    raise ValidationDomainError(
                        f"Unsupported filter operator '{op}' on '{field}'."
                    )
                if op in ("in", "nin") and not isinstance(value[op], list):
                    raise ValidationDomainError(
                        f"Operator '{op}' on '{field}' requires an array."
                    )

    @classmethod
    def parse(
        cls,
        *,
        allowed_fields: FrozenSet[str],
        filters: str | None = None,
        columns: str | None = None,
        sort: str | None = None,
        page: int = 1,
        limit: int = 20,
    ) -> QueryOptions:
        parsed_filters: dict[str, Any] = {}
        if filters is not None and filters.strip():
            try:
                raw_filters = json.loads(filters)
            except json.JSONDecodeError as exc:
                raise ValidationDomainError(
                    "Parameter 'filters' must be valid JSON."
                ) from exc

            if not isinstance(raw_filters, dict):
                raise ValidationDomainError("Parameter 'filters' must be a JSON object.")

            for field, value in raw_filters.items():
                if field.startswith("$"):
                    raise ValidationDomainError(f"Forbidden filter field '{field}'.")
                if field not in allowed_fields:
                    raise ValidationDomainError(
                        f"Field '{field}' is not allowed in 'filters'."
                    )
                cls._validate_filter_value(field, value)
                parsed_filters[field] = value

        parsed_columns: list[str] = []
        if columns is not None and columns.strip():
            for raw_col in columns.split(","):
                col = raw_col.strip()
                if not col:
                    continue
                if col not in allowed_fields:
                    raise ValidationDomainError(
                        f"Field '{col}' is not allowed in 'columns'."
                    )
                parsed_columns.append(col)

        parsed_sort: list[SortOption] = []
        if sort is not None and sort.strip():
            for token in sort.split(","):
                part = token.strip()
                if not part:
                    continue
                if ":" in part:
                    field_name, direction = part.split(":", 1)
                    field_name = field_name.strip()
                    direction = direction.strip().lower()
                else:
                    field_name, direction = part, "asc"

                if field_name not in allowed_fields:
                    raise ValidationDomainError(
                        f"Field '{field_name}' is not allowed in 'sort'."
                    )
                if direction not in ("asc", "desc"):
                    raise ValidationDomainError(
                        f"Invalid sort direction '{direction}'. Use 'asc' or 'desc'."
                    )
                parsed_sort.append(SortOption(field=field_name, direction=direction))  # type: ignore[arg-type]

        if page < 1:
            raise ValidationDomainError("Parameter 'page' must be >= 1.")
        if limit < 1 or limit > 100:
            raise ValidationDomainError("Parameter 'limit' must be between 1 and 100.")

        return QueryOptions(
            filters=parsed_filters,
            columns=parsed_columns,
            sort=parsed_sort,
            pagination=PaginationOption(page=page, limit=limit),
        )
