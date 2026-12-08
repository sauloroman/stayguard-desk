"""Dynamic query contract mirroring BiblioCloud's query.interface.ts."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Generic, Literal, TypeVar

T = TypeVar("T")

SortDirection = Literal["asc", "desc"]

ALLOWED_FILTER_OPERATORS = frozenset(
    {"eq", "ne", "gt", "gte", "lt", "lte", "in", "nin", "contains"}
)


@dataclass(frozen=True)
class SortOption:
    field: str
    direction: SortDirection = "asc"


@dataclass(frozen=True)
class PaginationOption:
    page: int = 1
    limit: int = 20


@dataclass
class QueryOptions:
    filters: dict[str, Any] = field(default_factory=dict)
    columns: list[str] = field(default_factory=list)
    sort: list[SortOption] = field(default_factory=list)
    pagination: PaginationOption = field(default_factory=PaginationOption)


@dataclass
class PaginatedResult(Generic[T]):
    data: list[T]
    total: int
    page: int
    limit: int
    total_pages: int
